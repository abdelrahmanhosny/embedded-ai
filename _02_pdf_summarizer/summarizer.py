import json
import os
import sys
from openai import OpenAI
from openai import APIConnectionError

try:
    import PyPDF2
except ImportError:
    print("Error: PyPDF2 is required. Install it with: pip install PyPDF2", file=sys.stderr)
    sys.exit(1)


def extract_pdf_text(pdf_path: str) -> str:
    if not os.path.isfile(pdf_path):
        print(f"Error: file not found: {pdf_path}", file=sys.stderr)
        sys.exit(1)

    try:
        with open(pdf_path, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            texts = []
            for page in reader.pages:
                page_text = page.extract_text() or ""
                texts.append(page_text)
    except Exception as e:
        print(f"Error: failed to read or parse PDF: {e}", file=sys.stderr)
        sys.exit(1)

    full_text = "\n\n".join(texts).strip()
    if not full_text:
        print("Error: no text could be extracted from the PDF.", file=sys.stderr)
        sys.exit(1)

    # Optional truncation to avoid overlong prompts; adjust as needed
    max_chars = 20000
    if len(full_text) > max_chars:
        full_text = full_text[:max_chars]

    return full_text


def main():
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} <path-to-pdf>", file=sys.stderr)
        sys.exit(1)

    pdf_path = sys.argv[1]

    data = {}
    path = ""
    jsonPath = ""
    url = ""
    try:
        path = os.environ["SNAP_DATA"]
    except KeyError:
        print("Error: not running in a snap environment.", file=sys.stderr)
        sys.exit(1)

    jsonPath = os.path.join(path, "inference-snap", "status", "status.json")
    try:
        with open(jsonPath) as f:
            data = json.load(f)
        print(f"Status: {data}")
        url = data["endpoints"]["openai"]
    except FileNotFoundError:
        print(
            f"Error: status file not found at {jsonPath}",
            file=sys.stderr,
        )
        sys.exit(1)

    print(f"Using OpenAI endpoint: {url}")

    pdf_text = extract_pdf_text(pdf_path)

    system_prompt = (
        "You are an assistant that summarizes documents.\n"
        "Given the full text extracted from a PDF, produce a clear, concise summary.\n"
        "- Identify the document's purpose and main topic.\n"
        "- Capture the key sections and arguments.\n"
        "- Include important numbers, definitions, and conclusions.\n"
        "- Remove redundancy and low-level details.\n"
        "Write the summary in plain language, as a few short paragraphs."
    )

    user_prompt = f"Summarize the following PDF document:\n\n{pdf_text}"

    try:
        client = OpenAI(base_url=url, api_key="dummy_key")

        models = client.models.list()
        model_name = models.data[0].id if models.data else ""
        print(f"Using model: {model_name}")

        stream = client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            stream=True,
        )

        print("Summary:")
        for chunk in stream:
            delta = chunk.choices[0].delta
            if delta and delta.content:
                print(delta.content, end="", flush=True)

        print()  # newline at end of streaming output
    except APIConnectionError as e:
        print(f"Error: unable to connect to {url}", file=sys.stderr)
        print(f"Details: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
