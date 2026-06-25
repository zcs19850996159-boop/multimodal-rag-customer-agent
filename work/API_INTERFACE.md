# RESTful API Interface

This project exposes one core endpoint for multimodal customer-service dialogue:

```text
POST /chat
```

The API accepts JSON text questions and optional Base64 image inputs. It returns the generated answer, session metadata, selected image IDs, and diagnostic routing fields for reproducibility.

## Endpoints

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/health` | Service health and vision-adapter status |
| `GET` | `/docs` | Browser-readable API documentation |
| `GET` | `/chat` | Browser test page |
| `POST` | `/chat` | Core customer-service chat endpoint |

## Authentication

Production deployments should enable Bearer Token authentication:

```bash
KAFU_API_TOKEN=your_token_here
API_AUTH_REQUIRED=1
```

Requests must then include:

```http
Authorization: Bearer your_token_here
```

For local development, leaving `KAFU_API_TOKEN` empty and setting `API_AUTH_REQUIRED=0` allows unauthenticated testing.

## Request Body

```json
{
  "question": "How do I use AF Mode on the camera?",
  "images": ["data:image/png;base64,..."],
  "session_id": "demo-session",
  "stream": false
}
```

| Field | Required | Type | Description |
| --- | --- | --- | --- |
| `question` | Yes | string | User question. Must contain at least one non-whitespace character. |
| `images` | No | string[] | Optional 0-3 images in `data:image/{png/jpg/jpeg/webp};base64,...` format. |
| `session_id` | No | string | Conversation ID for follow-up memory. If omitted, a new session ID is generated. |
| `stream` | No | boolean | Reserved for compatibility. Current implementation returns a full synchronous response. |

## Successful Response

```json
{
  "code": 0,
  "msg": "success",
  "data": {
    "answer": "Generated answer with <PIC> markers when manual images are referenced.",
    "session_id": "demo-session",
    "timestamp": 1781950000,
    "images": ["Manual10_97"],
    "ret": "\"Generated answer with <PIC>\", [\"Manual10_97\"]",
    "route": {
      "route_type": "manual",
      "manual_id": "Manual10"
    },
    "input_images": {
      "received": 1,
      "usable": 1,
      "used": true
    }
  }
}
```

## Local Curl Example

```bash
curl -X POST http://127.0.0.1:8765/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer ${KAFU_API_TOKEN}" \
  -d '{"question":"For the camera, how do I use AF Mode?","session_id":"demo"}'
```

## Notes

- The API key for the text model must be configured through environment variables and is never stored in source code.
- Uploaded images are used as retrieval context only. Final answers still rely on the knowledge base and evidence constraints.
- Runtime logs, caches, `.env` files, and local model weights are intentionally ignored by Git.
