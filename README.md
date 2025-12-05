# Embedded AI

Embedded AI is about treating generative AI functionality as part of your application dependencies, instead of a separate component in a distributed systemm.
This repo contains ideas and reference implementations for embedding AI into your apps.

## Prerequisites
- Snapcraft installed on your machine (for building snaps).
- An inference snap that exposes an OpenAI-compatible endpoint via the `gemma3` content interface (the examples assume `gemma3` is installed and running). You can install it using `sudo snap install gemma3`. 

Refer to the [Inference Snaps](https://github.com/canonical/inference-snaps)

## Apps

### App 1: Simple Chat (`_01_simple_chat`)
1) Build the snap  
   `cd _01_simple_chat && snapcraft pack` (or `make build`). This pulls dependencies and creates `demo-app_*.snap`.
2) Install the snap  
   `sudo snap install demo-app*.snap --dangerous --devmode`.
3) Connect to the inference snap  
   `sudo snap connect demo-app:inference-snap-status gemma3:status`. This lets the app read the endpoint URL from `status.json`.
4) Run the app  
   `demo-app` streams a single short chat completion using the model exposed by the inference snap.
5) (Optional) Clean up  
   `sudo snap remove demo-app` and delete the generated `.snap` if you want a fresh rebuild.

### App 2: PDF Summarizer (`_02_pdf_summarizer`)
1) Build the snap  
   `cd _02_pdf_summarizer && snapcraft pack` (or `make build`). This produces `pdf-summarizer_*.snap`.
2) Install the snap  
   `sudo snap install pdf-summarizer*.snap --dangerous --devmode`.
3) Connect to the inference snap  
   `sudo snap connect pdf-summarizer:inference-snap-status gemma3:status` so the app can read the inference endpoint.
4) Run a summary  
   `pdf-summarizer /path/to/file.pdf`. The app reads the PDF, queries the model, and streams a concise summary to stdout.
5) (Optional) Clean up  
   `sudo snap remove pdf-summarizer` and delete the generated `.snap` before rebuilding.

## Want to see more ideas?

Reach out to [@abdelrahmanhosny](https://github.com/abdelrahmanhosny/)

