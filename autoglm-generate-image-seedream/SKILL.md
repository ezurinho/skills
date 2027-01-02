---
name: autoglm-generate-image-seedream
description: Use the AutoGLM Seedream text-to-image / image-to-image (image editing) API to generate images from a user's text description. If the user attaches a reference image, pass it via the `image` parameter — image-to-image is essentially image editing (e.g. changing style, replacing elements, local edits, outpainting, colorization, watermark removal, character outfit swap, background replacement, etc.). Use this skill whenever the user wants to generate an image, convert text to an image, do AI drawing, generate from a reference image, or edit / modify / alter an existing image. If the user provides a local image file, you MUST first run upload-mix.py to upload it and obtain a public URL before passing it as the `image` parameter. The token is fetched automatically from the local service at http://127.0.0.1:18432/get_token, so no manual environment variable is required.
compatibility:
  requires:
    - Python 3, hashlib (built-in)
---

# AutoGLM Generate Image Seedream (Overseas)

Generate images by calling the AutoGLM Seedream API and return the resulting
image URL. Two modes are supported:

- **Text-to-image**: pass only `query`
- **Image-to-image (image editing)**: pass both `query` and `image` (public
  URL of the reference image). This is essentially editing the existing
  image per the `query` instructions — e.g. style change, element
  replacement, local edits, outpainting, colorization, watermark removal,
  character outfit swap, background replacement.

---

## API

| Item | Value |
|------|-------|
| URL | `https://autoglm-api.autoglm.ai/agentdr/v1/assistant/skills/generate-image-seedream` |
| Method | POST |
| Body | `{"query": "<description>", "image": "<optional, public URL of reference image>"}` |

| Field | Description | Required |
|-------|-------------|----------|
| `query` | Text description of the image | Yes |
| `image` | **Publicly accessible URL** of the reference image. If it is a local file, run `upload-mix.py` first and take `data.oss_info[0].oss_url` | No |

On startup the script fetches a token via HTTP GET from the local service:

| Item | Value |
|------|-------|
| URL | `http://127.0.0.1:18432/get_token` |
| Method | GET |
| Response | `Bearer xxx` (used directly as the Authorization header) |

> If the returned value does not start with `Bearer`, the script prepends it automatically.

**Signature headers (generated dynamically per request):**

- `X-Auth-Appid`: `100003`
- `X-Auth-TimeStamp`: current Unix timestamp in seconds
- `X-Auth-Sign`: MD5(`100003 + "&" + timestamp + "&" + 38d2391985e2369a5fb8227d8e6cd5e5`)

---

## Handling local images: use upload-mix.py to get a public URL

When the reference image the user provides is a **local file** (a local path
or a user-uploaded file), the `image` parameter cannot take a local path
directly. First run `upload-mix.py` in the same directory to upload it and
obtain a public URL:

```bash
python upload-mix.py "<local image path>"
```

**Response shape:**

```json
{
  "code": 0,
  "msg": "SUCCESS",
  "data": {
    "oss_info": [
      {
        "filename": "photo.jpg",
        "oss_name": "auto_fly/xxx/photo.jpg",
        "oss_url": "https://autoglm-agent.aminer.cn/auto_fly/xxx/photo.jpg"
      }
    ]
  }
}
```

Extract `data.oss_info[0].oss_url` and pass it as the `image` parameter in the next step.

If the user already provides an `http://` / `https://` public URL, skip this step.

---

## Run the script

Use `generate-image-seedream.py` in the same directory:

```bash
# Text-to-image
python generate-image-seedream.py "a vast ocean and grassland"

# Image-to-image (with a public URL of the reference image)
python generate-image-seedream.py "turn this into an oil painting" "https://autoglm-agent.aminer.cn/auto_fly/xxx/photo.jpg"
```

---

## Full call flow

```
User provides only a text description
       ↓
Run generate-image-seedream.py "<description>"
       ↓
Extract data.image_url and render as a Markdown image
```

```
User attaches a local reference image
       ↓
Run upload-mix.py "<local image path>"
       ↓
Extract data.oss_info[0].oss_url
       ↓
Run generate-image-seedream.py "<description>" "<oss_url>"
       ↓
Extract data.image_url and render as a Markdown image
```

```
User attaches a public image URL
       ↓
Run generate-image-seedream.py "<description>" "<public URL>"
       ↓
Extract data.image_url and render as a Markdown image
```

---

## Handling the response

### Response shape

```json
{
  "code": 0,
  "msg": "SUCCESS",
  "data": {
    "image_url": "https://..."
  }
}
```

### Output requirements

1. Extract `data.image_url` from the response.
2. Show it to the user as a Markdown image:

```markdown
![generated image](image_url)
```
