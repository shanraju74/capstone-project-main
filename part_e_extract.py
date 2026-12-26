# part_e_extract.py
import os
import mock_llm
import csv
import pandas as pd
import json
import datetime
import zoneinfo

FILE_PATH = os.path.join("data/clean", "tickets.csv")
OUTPUT_FILE_PATH = os.path.join("outputs", "part_e_extraction_log.csv")
df_tickets = pd.read_csv(FILE_PATH)

# Define the contract.
CONTRACT = {
    "customer_name": {"required": False, "type": "str", "nullable": True},
    "product": {"required": False, "type": "str", "nullable": True},
    "issue_type": {
        "required": True,
        "type": "str",
        "allowed": ["cancellation", "billing", "technical", "other"],
    },
    "urgency": {
        "required": True,
        "type": "str",
        "allowed": ["urgent", "low", "normal"],
    },
    "refund_requested": {"required": False, "type": "bool", "nullable": True},
    "amount_inr": {"required": False, "type": "float", "nullable": True},
}

# Define the contract validation.
def check(result: dict, contract: dict = CONTRACT) -> list[str]:
    problems = []

    if not isinstance(result, dict):
        return ["Payload must be a dictionary."]

    type_map = {
        "str": str,
        "bool": bool,
        "float": (int, float),  # Allows whole numbers like 500 for float fields
        "int": int,
    }

    for field, rules in contract.items():
        # 1. Check for missing required fields
        if field not in result:
            if rules.get("required", False):
                problems.append(f"Missing required field: '{field}'")
            continue

        value = result[field]

        # 2. Check for None (null) values
        if value is None:
            if not rules.get("nullable", False):
                problems.append(f"Field '{field}' cannot be null (None)")
            continue

        # 3. Check data types (Note: in Python, bool is a subclass of int)
        expected_type_name = rules.get("type")
        expected_type = type_map.get(expected_type_name)

        if expected_type:
            is_bool_for_number = expected_type_name in (
                "int",
                "float",
            ) and isinstance(value, bool)
            if not isinstance(value, expected_type) or is_bool_for_number:
                problems.append(
                    f"Wrong type for '{field}': expected {expected_type_name}, got {type(value).__name__}"
                )
                continue  # Skip allowed-values check if type is already wrong

        # 4. Check allowed values
        if "allowed" in rules and value not in rules["allowed"]:
            problems.append(
                f"Invalid value for '{field}': '{value}'. Allowed values: {rules['allowed']}"
            )

    return problems


def log_msg(msg):
    curr_dt = datetime.datetime.now(zoneinfo.ZoneInfo("Asia/Kolkata"))
    curr_dt = str(curr_dt)

    file_exists = os.path.exists(OUTPUT_FILE_PATH)
    with open(OUTPUT_FILE_PATH, "a", encoding="utf-8") as f:
        writer = csv.writer(f)

        #Write header info only when the first time the file is created and not later when appending rows to log file.
        if not file_exists:
            writer.writerow(["Log Message", "Log Date"])
        writer.writerow([msg, curr_dt])

def clean_for_prompt(text):
    return " ".join(text.replace("!", "").split())

def build_prompt(text, feedback=""):
    prompt = f"""
INSTRUCTION: Write only valid json following this contract {CONTRACT};
Feedback: {feedback if feedback != "" else "None"};
MESSAGE: {clean_for_prompt(text)}
"""
    return prompt

def parse(raw):
    if raw is None or not raw.strip():
        return False
    try:
        data = json.loads(raw)
        return True
    except json.JSONDecodeError:
        return False


def extract(ticket_id, text, max_attempts):
    # Validate the input parameters.
    if (ticket_id is None) or (str(ticket_id).strip() == ""):
        print("Invalid ticket in the input. Processing stopped!")
        return ("", False, 0)
     
    if (text is None) or (str(text).strip() == ""):
        print("Invalid prompt in the input. Processing stopped!")
        return ("", False, 0)

    if max_attempts <= 0:
        print("Invalid attempts in the input. Processing stopped!")
        return ("", False, 0)

    feedback = ""
    extracted_text = ""
    log_message = ""
    is_parse_failure = False
    is_validation_failure = False
    num_attempt_count = 0
    b_extraction_success = False
    
    for n_attempt in range(1, max_attempts + 1):
        num_attempt_count += 1
        prompt = build_prompt(text, feedback)
        # Assuming mock_llm contains a mock_extract function based on standard patterns
        extracted_text = mock_llm.mock_extract(prompt, ticket_id, n_attempt)

        if not parse(extracted_text):
            # parse failed for invalid json error.
            feedback = "Your previous response was invalid: failed for invalid json while parsing your previous response. Please return a valid json as response."
            is_parse_failure = True
            is_validation_failure = False
            continue
        else: 
            try:
                parsed_dict = json.loads(extracted_text)
            except Exception:
                parsed_dict = {}
            probs_list = check(parsed_dict, CONTRACT)

            if not probs_list:
                is_parse_failure = False
                is_validation_failure = False
                log_message = f"Ticket#: {ticket_id} successfully parsed and validated!"
                b_extraction_success = True
                break
            else:
                feedback = "Your previous response was invalid: failed for validation against CONTRACT while validating your previous response against CONTRACT. Please return a valid json that conforms to the CONTRACT in the prompt as response."
                is_parse_failure = False
                is_validation_failure = True
                continue

    if not b_extraction_success:
        log_message = f"Ticket#: {ticket_id} rejected with the following failure reason: "
        if is_parse_failure:
            log_message += "Parse Failure!"
            extracted_text = ""
        if is_validation_failure:
            log_message += "Validation Failure!"
            extracted_text = ""

    # Log the success or failure message.
    log_msg(log_message)

    return (extracted_text, b_extraction_success, num_attempt_count)


if __name__ == "__main__":
    df_first_300_tickets = df_tickets.head(300)
    MAX_ATTEMPTS = [1, 2, 3]
    extraction_status_msg = ["Failure","Success"]
    
    # MAX_ATTEMPTS = 1
    for index in range(len(df_first_300_tickets)):
        ticket = df_first_300_tickets.iloc[index]
        tkt_id = ticket["ticket_id"]
        txt = ticket["text"]
        
        extracted_txt, extraction_status, n_attempt_cnt = extract(tkt_id, txt, MAX_ATTEMPTS[0])
     
        if (extracted_txt.strip() == "") and (not extraction_status):
            continue
        else:
            OUT_FILE = os.path.join("outputs", "tickets_extracted_success_MaxAttempt1.csv")
            # Using append mode with header conditional check
            file_exists = os.path.exists(OUT_FILE)
            with open(OUT_FILE, "a", encoding="utf-8", newline='') as of:
                writer = csv.writer(of)
                if not file_exists:
                    writer.writerow(["Ticket_Id", "Max_Attempts", "Num_Attempts", "Extraction_Status", "Extracted_Text"])
                writer.writerow([tkt_id, MAX_ATTEMPTS[0], n_attempt_cnt, extraction_status_msg[int(extraction_status)], extracted_txt])

    # MAX_ATTEMPTS = 2
    for index in range(len(df_first_300_tickets)):
        ticket1 = df_first_300_tickets.iloc[index]
        tkt_id1 = ticket1["ticket_id"]
        txt1 = ticket1["text"]
        
        extracted_txt_1, extraction_status_1, n_attempt_cnt_1 = extract(tkt_id1, txt1, MAX_ATTEMPTS[1])
  
        if (extracted_txt_1.strip() == "") and (not extraction_status_1):
            continue
        else:
            OUT_FILE_1 = os.path.join("outputs", "tickets_extracted_success_MaxAttempt2.csv")
            file_exists_1 = os.path.exists(OUT_FILE_1)
            with open(OUT_FILE_1, "a", encoding="utf-8", newline='') as of1:
                writer = csv.writer(of1)
                if not file_exists_1:
                    writer.writerow(["Ticket_Id", "Max_Attempts", "Num_Attempts", "Extraction_Status", "Extracted_Text"])
                writer.writerow([tkt_id1, MAX_ATTEMPTS[1], n_attempt_cnt_1, extraction_status_msg[int(extraction_status_1)], extracted_txt_1])

    # MAX_ATTEMPTS = 3
    for index in range(len(df_first_300_tickets)):
        ticket2 = df_first_300_tickets.iloc[index]
        tkt_id2 = ticket2["ticket_id"]
        txt2 = ticket2["text"]

        extracted_txt_2, extraction_status_2, n_attempt_cnt_2 = extract(tkt_id2, txt2, MAX_ATTEMPTS[2])
         
        if (extracted_txt_2.strip() == "") and (not extraction_status_2):
            continue
        else:
            OUT_FILE_2 = os.path.join("outputs", "tickets_extracted_success_MaxAttempt3.csv")
            file_exists_2 = os.path.exists(OUT_FILE_2)
            with open(OUT_FILE_2, "a", encoding="utf-8", newline='') as of2:
                writer = csv.writer(of2)
                if not file_exists_2:
                    writer.writerow(["Ticket_Id", "Max_Attempts", "Num_Attempts", "Extraction_Status", "Extracted_Text"])
                writer.writerow([tkt_id2, MAX_ATTEMPTS[2], n_attempt_cnt_2, extraction_status_msg[int(extraction_status_2)], extracted_txt_2])

    print("The extraction process completed successfully!")