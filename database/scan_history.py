
from db_connection import get_connection


# SAVE SCAN RESULTS

def save_scan(user_id, url, rule_result, ml_result, final_result):

    connection = get_connection()
    cursor = connection.cursor()

    try:

        query = """
        INSERT INTO scan_history
        (
            user_id,
            url,
            rule_prediction,
            risk_score,
            risk_level,
            ml_prediction,
            ml_confidence,
            final_result,
            agreement
        )
        VALUES (%s, %s, %s, %s, %s,
                %s, %s, %s, %s)
        """

        values = (
            user_id,
            url,
            rule_result["result"],
            rule_result["score"],
            rule_result["risk_level"],
            ml_result["result"],
            ml_result["confidence"],
            final_result["result"],
            final_result["agreement"]
        )

        cursor.execute(query, values)

        connection.commit()

    finally:

        cursor.close()
        connection.close()


# RETRIEVE SCAN HISTORY

def get_history(user_id):

    connection = get_connection()

    cursor = connection.cursor(dictionary=True)

    try:

        cursor.execute("""
            SELECT id, url, rule_prediction, risk_score, risk_level,
                   ml_prediction, ml_confidence, final_result,
                   agreement, scanned_at
            FROM scan_history
            WHERE user_id = %s
            ORDER BY scanned_at DESC, id DESC
        """, (user_id,))

        records = cursor.fetchall()

        for record in records:

            if record["ml_confidence"] is not None:

                record["ml_confidence"] = float(
                    record["ml_confidence"]
                )

            record["scanned_at"] = (
                record["scanned_at"].strftime(
                    "%d-%m-%Y %H:%M:%S"
                )
            )

        return records

    finally:

        cursor.close()
        connection.close()
