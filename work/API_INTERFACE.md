# RESTful API Interface

This document describes the public HTTP interface of the multimodal customer-service agent. The service exposes one core endpoint for customer dialogue:

```text
POST /chat
```

The endpoint accepts JSON text questions and optional Base64 image inputs. It returns the generated answer, conversation metadata, selected knowledge-base image IDs, and optional diagnostic fields for integration and observability.

## 1. Basic Information

| Item | Value |
| --- | --- |
| API style | RESTful API |
| Core endpoint | `POST /chat` |
| Transport | HTTP/1.1 for local testing, HTTPS recommended for production |
| Encoding | UTF-8 |
| Request format | JSON |
| Response format | JSON |
| Authentication | Bearer Token |
| Text timeout target | 20 seconds |
| Multimodal timeout target | 30 seconds |

Auxiliary endpoints:

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/health` | Service health, asset status, vision-adapter status |
| `GET` | `/docs` | Browser-readable API documentation |
| `GET` | `/chat` | Browser test page |
| `POST` | `/chat` | Core customer-service chat endpoint |

## 2. Authentication

Production deployments should enable Bearer Token authentication:

```bash
KAFU_API_TOKEN=<service-token>
API_AUTH_REQUIRED=1
```

Each request must include:

```http
Authorization: Bearer <service-token>
```

For local development, leaving `KAFU_API_TOKEN` empty and setting `API_AUTH_REQUIRED=0` allows unauthenticated testing.

## 3. Request Header

| Header | Required | Type | Description | Example |
| --- | --- | --- | --- | --- |
| `Content-Type` | Yes | string | Must be JSON | `application/json` |
| `Authorization` | Production yes | string | Bearer Token | `Bearer sk_kafu_xxx` |
| `X-Request-Id` | No | string | Request trace ID | `kf_req_123e4567` |
| `X-Client-Type` | No | string | Client source for logging | `web` |

## 4. Request Body

```json
{
  "question": "How do I use AF Mode on the camera?",
  "images": ["data:image/png;base64,..."],
  "session_id": "demo-session",
  "stream": false
}
```

| Field | Required | Type | Default | Description |
| --- | --- | --- | --- | --- |
| `question` | Yes | string | - | User question. Must contain at least one non-whitespace character. |
| `images` | No | string[] | `[]` | 0-3 images in `data:image/{png/jpg/jpeg/webp};base64,...` format. |
| `session_id` | No | string | auto-generated | Conversation ID for follow-up memory. |
| `stream` | No | boolean | `false` | Reserved for compatibility. Current implementation returns a full synchronous response. |

Image constraints:

- Supported MIME types: `png`, `jpg`, `jpeg`, `webp`.
- Each image should be no larger than 5 MB after Base64 decoding.
- Invalid images are ignored or reported in `data.input_images`; the text question still follows the standard RAG path when possible.

## 5. Successful Response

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

| Field | Type | Description |
| --- | --- | --- |
| `code` | number | `0` means success. |
| `msg` | string | Human-readable status message. |
| `data.answer` | string | Final answer for the customer. |
| `data.session_id` | string | Conversation ID used for follow-up memory. |
| `data.timestamp` | number | Unix timestamp in seconds. |
| `data.images` | string[] | Knowledge-base image IDs referenced by the answer. |
| `data.ret` | string | Compatibility export field: `"answer", ["image_id"]`. |
| `data.route` | object | Diagnostic route information for integration debugging. |
| `data.input_images` | object | Image reception and vision-usage summary. |

Client applications should display `data.answer` as the primary response. `data.images`, `data.ret`, `data.route`, and `data.input_images` are optional integration fields.

## 6. Error Responses

Authentication failure:

```json
{
  "code": 401,
  "msg": "unauthorized",
  "data": {
    "answer": "Unauthorized"
  }
}
```

Invalid request:

```json
{
  "code": 400,
  "msg": "question is required",
  "data": {
    "answer": "question is required"
  }
}
```

Server error:

```json
{
  "code": 500,
  "msg": "internal error",
  "data": {
    "answer": "服务暂时不可用，请稍后重试。"
  }
}
```

## 7. Curl Examples

Text question:

```bash
curl -X POST http://127.0.0.1:8765/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer ${KAFU_API_TOKEN}" \
  -d '{"question":"For the camera, how do I use AF Mode?","session_id":"demo"}'
```

Text and image:

```bash
curl -X POST http://127.0.0.1:8765/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer ${KAFU_API_TOKEN}" \
  -d '{"question":"Please identify the warning shown in this image.","images":["data:image/png;base64,..."],"session_id":"demo-image"}'
```

Health check:

```bash
curl http://127.0.0.1:8765/health
```

## 8. Security and Operations

- Text-model API keys must be configured through environment variables and must not be committed to source code.
- Runtime logs, caches, `.env` files, private keys, local model weights, and generated answer batches are ignored by Git.
- Production deployments should terminate HTTPS at the gateway or reverse proxy.
- The service is stateless at the HTTP layer. Conversation memory is keyed by `session_id`, which allows horizontal deployment when paired with shared storage.
- Uploaded images are used as retrieval context only. Final answers remain constrained by the knowledge base and evidence pack.
