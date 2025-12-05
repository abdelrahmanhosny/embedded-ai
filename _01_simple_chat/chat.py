import json
import os
import sys
from openai import OpenAI
from openai import APIConnectionError


def main():
    data = {}
    path = ""
    jsonPath = ""
    url = ""
    try:
        path = os.environ["SNAP_DATA"]
    except KeyError:
        print("Error: not running in a snap environment.", file=sys.stderr)
        sys.exit(1)

    jsonPath = path + "/inference-snap/status/status.json"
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

    try:
        client = OpenAI(base_url=url, api_key="dummy_key")
        
        # Some servers require model names in the requests, query from the /models endpoint
        models = client.models.list()
        # There may be multiple models; pick the first one
        model_name = models.data[0].id if models.data else ""
        print(f"Using model: {model_name}")
        
        stream = client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {
                    "role": "user",
                    "content": "Write a one-sentence bedtime story about a unicorn.",
                },
            ],
            stream=True,
        )

        print("Response received")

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
