# utils/json_parser.py

import json
import re


class JSONParseError(
    Exception
):
    pass


def parse_json(
    text: str,
):

    if not text:
        raise JSONParseError(
            "Empty LLM response."
        )

    match = re.search(
        r"\{.*\}",
        text,
        re.DOTALL,
    )

    if not match:
        raise JSONParseError(
            f"No JSON found.\n{text}"
        )

    try:
        return json.loads(
            match.group(0)
        )

    except Exception as e:
        raise JSONParseError(
            str(e)
        )

def safe_json_loads(text: str):
    text = text.strip()

    # remove markdown fences
    text = re.sub(r"```json", "", text)
    text = re.sub(r"```", "", text)

    # extract first JSON object if extra text exists
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        text = match.group(0)

    return json.loads(text)