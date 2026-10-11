# FileSharer

A tiny self-hosted server for sending astrophotography from my iPhone to my laptop over the local network. No cloud involved.

## How it works

1. An iOS Shortcut sends each photo as an HTTP POST (multipart form, field name `file`).
2. A FastAPI server receives it, reads the upload in 1 MB chunks, and saves it to the images folder.
3. The server replies with the filename and byte count.

## Run it

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install "fastapi[standard]" python-multipart
fastapi dev main.py --host 0.0.0.0
```

Then open `http://<laptop-ip>:8000/docs` from the phone to test.

## iOS Shortcut

**Select Photos** (multiple) → **Repeat with Each** → **Get Contents of URL**
- URL: `http://<laptop-ip>:8000/upload`
- Method: POST, Request Body: Form
- Field: File, key `file`, value `Repeat Item`

## Notes

- Developed on Windows + WSL2. The phone could not reach the server until I enabled mirrored networking (`networkingMode=mirrored` in `.wslconfig`) and opened port 8000 in the firewall.
- Most campus Wi-Fi blocks device-to-device traffic. A phone hotspot works as a fallback.

## Next

- Write to a temp file, then rename, so partial uploads never look complete
- SHA-256 checksum on every upload
- SQLite catalog (filename, size, hash, time)
- Tailscale for access away from home