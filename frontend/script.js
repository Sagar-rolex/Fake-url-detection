
const localFrontend = window.location.protocol === "file:" || (
    ["127.0.0.1", "localhost"].includes(window.location.hostname) &&
    ["8000", "8080"].includes(window.location.port)
);
const API_URL = localFrontend ? "http://127.0.0.1:5000" : "";

let currentUser = null;
let csrfToken = null;
let authMode = "login";
let historyRequestId = 0;
let scanRequestId = 0;

function apiFetch(path, options = {}) {
    const headers = new Headers(options.headers || {});
    if (options.method === "POST" && csrfToken) {
        headers.set("X-CSRF-Token", csrfToken);
    }
    return fetch(API_URL + path, { ...options, headers, credentials: "include", cache: "no-store" });
}

function setAuthMessage(text, isError = false) {
    const message = document.getElementById("authMessage");
    message.textContent = text;
    message.className = isError ? "danger" : "";
}

function setPasswordVisibility(button, visible) {
    const input = document.getElementById(button.getAttribute("aria-controls"));
    const start = input.selectionStart;
    const end = input.selectionEnd;
    input.type = visible ? "text" : "password";
    if (document.activeElement === input && start !== null && end !== null) {
        input.setSelectionRange(start, end);
    }
    button.dataset.visible = String(visible);
    const label = `${visible ? "Hide" : "Show"} ${button.dataset.passwordLabel}`;
    button.setAttribute("aria-label", label);
    button.title = label;
}

const passwordToggles = document.querySelectorAll(".password-toggle");
passwordToggles.forEach(button => {
    button.addEventListener("mousedown", event => {
        const input = document.getElementById(button.getAttribute("aria-controls"));
        if (document.activeElement === input) {
            event.preventDefault();
        }
    });
    button.addEventListener("click", () => {
        setPasswordVisibility(button, button.dataset.visible !== "true");
    });
});

function updatePasswordRules(password) {
    const length = Array.from(password).length;
    const rules = {
        length: length >= 8 && length <= 128,
        upper: /\p{Lu}/u.test(password),
        lower: /\p{Ll}/u.test(password),
        number: /\p{Nd}/u.test(password),
        special: /[\p{P}\p{S}]/u.test(password)
    };

    document.querySelectorAll("[data-password-rule]").forEach(item => {
        const met = rules[item.dataset.passwordRule];
        item.classList.toggle("met", met);
        item.setAttribute("aria-label", `${item.textContent}: ${met ? "met" : "pending"}`);
    });
    return Object.values(rules).every(Boolean);
}

document.getElementById("authPassword").addEventListener("input", event => {
    if (authMode === "signup") {
        updatePasswordRules(event.target.value);
    }
});

function setAuthMode(mode) {
    authMode = mode;
    const signingUp = mode === "signup";
    const loginMode = document.getElementById("loginMode");
    const signupMode = document.getElementById("signupMode");
    loginMode.classList.toggle("active", !signingUp);
    signupMode.classList.toggle("active", signingUp);
    loginMode.setAttribute("aria-pressed", String(!signingUp));
    signupMode.setAttribute("aria-pressed", String(signingUp));
    document.getElementById("authTitle").textContent = signingUp ? "Create your account" : "Log in to URL Shield";
    document.getElementById("authDescription").textContent = signingUp
        ? "Create an account to scan URLs and save your own scan history."
        : "Access the scanner and your personal scan history.";
    document.getElementById("nameField").hidden = !signingUp;
    document.getElementById("authName").required = signingUp;
    document.getElementById("confirmField").hidden = !signingUp;
    document.getElementById("confirmPassword").required = signingUp;
    document.getElementById("passwordHint").hidden = !signingUp;
    const password = document.getElementById("authPassword");
    password.autocomplete = signingUp ? "new-password" : "current-password";
    password.minLength = signingUp ? 8 : 1;
    if (signingUp) {
        password.setAttribute("aria-describedby", "passwordHint");
    } else {
        password.removeAttribute("aria-describedby");
    }
    password.value = "";
    document.getElementById("confirmPassword").value = "";
    updatePasswordRules("");
    passwordToggles.forEach(button => setPasswordVisibility(button, false));
    document.getElementById("authSubmit").textContent = signingUp ? "Create account" : "Log in";
    setAuthMessage("");
}

function updateAuthState(data) {
    const previousUserId = currentUser?.id;
    currentUser = data.user;
    csrfToken = data.csrf_token;
    const signedIn = Boolean(currentUser);

    document.getElementById("account").hidden = signedIn;
    document.getElementById("authLink").hidden = signedIn;
    document.getElementById("accountActions").hidden = !signedIn;
    document.getElementById("accountName").textContent = currentUser?.name || "";
    document.getElementById("scanner").hidden = !signedIn;
    document.getElementById("history").hidden = !signedIn;
    document.getElementById("scannerLink").hidden = !signedIn;
    document.getElementById("historyLink").hidden = !signedIn;
    document.getElementById("authSubmit").disabled = !csrfToken;

    if (previousUserId !== currentUser?.id) {
        historyRequestId++;
        scanRequestId++;
        document.getElementById("results").hidden = true;
        document.getElementById("urlInput").value = "";
        document.getElementById("message").textContent = "";
        document.getElementById("historyMessage").textContent = "";
        document.getElementById("historyBody").replaceChildren();
        const scanButton = document.getElementById("scanButton");
        scanButton.disabled = false;
        scanButton.textContent = "Analyze URL";
        if (signedIn) {
            loadHistory();
        }
    }
}

async function loadAuthSession() {
    try {
        const response = await apiFetch("/auth/session");
        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.error || "Unable to check your account.");
        }
        updateAuthState(data);
        setAuthMessage("");
    } catch (error) {
        setAuthMessage(error.message || "Unable to connect. Refresh the page to try again.", true);
    }
}

document.getElementById("loginMode").addEventListener("click", () => setAuthMode("login"));
document.getElementById("signupMode").addEventListener("click", () => setAuthMode("signup"));

document.getElementById("authForm").addEventListener("submit", async event => {
    event.preventDefault();
    const form = event.currentTarget;
    const submit = document.getElementById("authSubmit");
    const password = document.getElementById("authPassword").value;
    const signingUp = authMode === "signup";
    const route = signingUp ? "/auth/signup" : "/auth/login";

    if (signingUp && !updatePasswordRules(password)) {
        setAuthMessage("Please meet all password requirements.", true);
        return;
    }

    if (signingUp && password !== document.getElementById("confirmPassword").value) {
        setAuthMessage("Passwords must match.", true);
        return;
    }

    const data = { email: document.getElementById("authEmail").value, password };
    if (signingUp) {
        data.name = document.getElementById("authName").value;
    }
    submit.disabled = true;
    document.getElementById("loginMode").disabled = true;
    document.getElementById("signupMode").disabled = true;
    setAuthMessage(signingUp ? "Creating your account..." : "Logging in...");

    try {
        const response = await apiFetch(route, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(data)
        });
        const result = await response.json();
        if (!response.ok) {
            if (response.status === 403) {
                await loadAuthSession();
            }
            throw new Error(result.error || "Account request failed.");
        }
        form.reset();
        updatePasswordRules("");
        passwordToggles.forEach(button => setPasswordVisibility(button, false));
        updateAuthState(result);
        setAuthMessage("");
        window.location.hash = "scanner";
    } catch (error) {
        setAuthMessage(error.message, true);
    } finally {
        submit.disabled = !csrfToken;
        document.getElementById("loginMode").disabled = false;
        document.getElementById("signupMode").disabled = false;
    }
});

document.getElementById("logoutButton").addEventListener("click", async event => {
    const button = event.currentTarget;
    button.disabled = true;
    try {
        const response = await apiFetch("/auth/logout", { method: "POST" });
        const result = await response.json();
        if (!response.ok) {
            throw new Error(result.error || "Unable to log out.");
        }
        updateAuthState(result);
        setAuthMode("login");
        window.location.hash = "account";
    } catch (error) {
        const message = document.getElementById("message");
        message.textContent = error.message;
        message.className = "danger";
    } finally {
        button.disabled = false;
    }
});

// ANALYZE URL

async function analyzeURL() {

    if (!currentUser) {
        window.location.hash = "account";
        return;
    }
    const userId = currentUser.id;
    const requestId = ++scanRequestId;

    const url = document
        .getElementById("urlInput")
        .value.trim();

    const message =
        document.getElementById("message");

    const results =
        document.getElementById("results");

    const button =
        document.getElementById("scanButton");

    results.hidden = true;

    if (!url) {

        message.textContent = "Please enter a URL.";

        message.className = "danger";

        return;
    }

    button.disabled = true;

    button.textContent = "Analyzing...";

    message.textContent = "Analyzing URL...";

    message.className = "";

    try {

        const response = await apiFetch(
            "/detect",
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    url: url
                })
            }
        );

        const data = await response.json();

        if (requestId !== scanRequestId || currentUser?.id !== userId) {
            return;
        }

        if (!response.ok) {
            if (response.status === 401 || response.status === 403) {
                await loadAuthSession();
                if (!currentUser) {
                    window.location.hash = "account";
                    return;
                }
            }

            throw new Error(
                data.error || "Detection failed."
            );

        }

        const rule = data.rule_based;

        const dt = data.machine_learning;


        const final = data.final_recommendation;


        // RULE-BASED RESULT

        displayPrediction(
            "ruleResult",
            rule
        );

        document.getElementById("riskScore")
            .textContent = rule.score + " / 100";

        document.getElementById("riskLevel")
            .textContent = "Risk Level: " + rule.risk_level;


        // DETECTION REASONS

        const reasons =
            document.getElementById("reasons");

        reasons.replaceChildren();

        const reasonList = rule.reasons.length
            ? rule.reasons
            : ["No suspicious rules triggered."];

        reasonList.forEach(reason => {

            const li = document.createElement("li");

            li.textContent = reason;

            reasons.appendChild(li);

        });


        // DECISION TREE RESULT

        displayPrediction(
            "mlResult",
            dt
        );

        document.getElementById("confidence")
            .textContent = dt.confidence + "%";


        // FINAL RECOMMENDATION

        const finalElement =
            document.getElementById("finalResult");

        finalElement.textContent = final.result;

        if (final.risk === "High") {

            finalElement.className = "danger";

        } else if (final.risk === "Moderate") {

            finalElement.className = "warning";

        } else {

            finalElement.className = "safe";

        }

        document.getElementById("finalRisk")
            .textContent = "Overall Risk: " + final.risk;

        document.getElementById("voteSummary")
            .textContent =
                "Legitimate votes: " + final.legitimate_votes +
                " | Phishing votes: " + final.phishing_votes;

        const recommendation =
            document.getElementById("recommendation");

        recommendation.textContent = final.advice;

        recommendation.className =
            finalElement.className;


        // DISPLAY URL FEATURES

        displayFeatures(rule.features);


        // SHOW RESULTS

        results.hidden = false;

        if (data.history_saved) {

            message.textContent =
                "Analysis completed successfully.";

            message.className = "safe";

        } else {

            message.textContent =
                "Analysis completed, but history "
                + "could not be saved.";

            message.className = "warning";

        }

        loadHistory();

    } catch (error) {
        if (requestId !== scanRequestId || currentUser?.id !== userId) {
            return;
        }

        message.textContent =
            "Error: " + error.message;

        message.className = "danger";

    } finally {

        if (requestId === scanRequestId && currentUser?.id === userId) {
            button.disabled = false;
            button.textContent = "Analyze URL";
        }

    }
}


// DISPLAY MODEL PREDICTION

function displayPrediction(id, model) {

    const element = document.getElementById(id);

    element.textContent = model.result;

    element.className =
        model.prediction === 0
            ? "danger"
            : "safe";

}


// DISPLAY EXTRACTED FEATURES

function displayFeatures(features) {

    const grid =
        document.getElementById("featureGrid");

    grid.replaceChildren();

    const featureList = [

        ["URL Length", features.url_length],

        ["IP Address Present",
            features.has_ip_address ? "Yes" : "No"],

        ["Dot Count", features.dot_count],

        ["HTTPS Enabled",
            features.https_flag ? "Yes" : "No"],

        ["Path Length", features.path_length],

        ["Number of Digits",
            features.number_of_digits],

        ["Numeric Characters",
            Number(features.percentage_numeric_chars)
                .toFixed(2) + "%"],

        ["Suspicious File Extension",
            features.suspicious_file_extension
                ? "Yes" : "No"]

    ];

    featureList.forEach(([name, value]) => {

        const item = document.createElement("div");

        item.className = "feature-item";

        const label = document.createElement("span");

        label.textContent = name;

        const result = document.createElement("strong");

        result.textContent = value;

        item.appendChild(label);

        item.appendChild(result);

        grid.appendChild(item);

    });
}


// LOAD SCAN HISTORY

async function loadHistory() {

    if (!currentUser) {
        return;
    }
    const requestId = ++historyRequestId;
    const userId = currentUser.id;

    const tableBody =
        document.getElementById("historyBody");

    const message =
        document.getElementById("historyMessage");

    message.textContent = "Loading history...";

    try {

        const response = await apiFetch(
            "/history"
        );

        const data = await response.json();
        if (requestId !== historyRequestId || currentUser?.id !== userId) {
            return;
        }

        if (!response.ok) {
            if (response.status === 401) {
                await loadAuthSession();
                return;
            }

            throw new Error(data.error);

        }

        tableBody.replaceChildren();

        if (data.history.length === 0) {

            message.textContent =
                "No scan history available.";

            return;

        }

        data.history.forEach(record => {

            const row = document.createElement("tr");

            const values = [

                record.url,

                record.rule_prediction,

                record.ml_prediction,


                record.final_result || "Previous scan",

                record.scanned_at

            ];

            values.forEach((value, index) => {

                const cell =
                    document.createElement("td");

                cell.textContent = value;

                // Apply colors only to prediction columns

                if (index >= 1 && index <= 3) {

                    if (value === "Likely Phishing") {

                        cell.className = "danger";

                    }

                    else if (value === "Likely Legitimate") {

                        cell.className = "safe";

                    }

                    else if (value === "Proceed with Caution") {

                        cell.className = "warning";

                    }

                }

                row.appendChild(cell);

            });

            tableBody.appendChild(row);

        });

        message.textContent =
            data.history.length + " scan records";

    } catch (error) {

        if (requestId === historyRequestId && currentUser?.id === userId) {
            message.textContent = "Unable to load scan history.";
        }

    }
}


// ENTER KEY SUPPORT

document.getElementById("urlInput")
    .addEventListener("keydown", function(event) {

        if (
            event.key === "Enter" &&
            !document.getElementById("scanButton").disabled
        ) {

            analyzeURL();

        }

    });


// RESTORE THE USER SESSION ON PAGE OPEN

window.addEventListener(
    "DOMContentLoaded",
    loadAuthSession
);
