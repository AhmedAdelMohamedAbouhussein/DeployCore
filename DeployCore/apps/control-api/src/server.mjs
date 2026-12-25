/**
 * control-api entrypoint (Wave 1 walking skeleton)
 * Exposes /healthz, /readyz, /api/v1/auth/github, and /api/v1/auth/me
 * with correlation_id propagation and structured JSON logs (NFR7.1 / NFR7.2).
 */
import http from "node:http";
import crypto from "node:crypto";
import {
  generateSigningKeyPair,
  verifyAccessToken,
  buildGitHubAuthorizeUrl,
} from "./identity/jwt.mjs";

const PORT = Number(process.env.PORT || 4000);
const GITHUB_CLIENT_ID = process.env.GITHUB_CLIENT_ID || "local-dev-client-id";
const GITHUB_OAUTH_CALLBACK_URL =
  process.env.GITHUB_OAUTH_CALLBACK_URL || "http://localhost:4000/api/v1/auth/github/callback";

const { publicKey, privateKey } = generateSigningKeyPair();

function sendJson(res, status, body, correlationId) {
  res.writeHead(status, {
    "Content-Type": "application/json",
    "X-Correlation-Id": correlationId,
  });
  res.end(JSON.stringify(body));
}

function logEvent(level, message, correlationId, extra = {}) {
  console.log(
    JSON.stringify({
      ts: new Date().toISOString(),
      level,
      service: "control-api",
      correlation_id: correlationId,
      message,
      ...extra,
    })
  );
}

const server = http.createServer((req, res) => {
  const correlationId = req.headers["x-correlation-id"] || crypto.randomUUID();
  const url = new URL(req.url || "/", `http://${req.headers.host || "localhost"}`);

  logEvent("info", "request", correlationId, { method: req.method, path: url.pathname });

  if (url.pathname === "/healthz" || url.pathname === "/api/v1/healthz") {
    return sendJson(res, 200, { status: "ok", service: "control-api" }, correlationId);
  }
  if (url.pathname === "/readyz" || url.pathname === "/api/v1/readyz") {
    return sendJson(res, 200, { status: "ready", service: "control-api" }, correlationId);
  }

  if (url.pathname === "/api/v1/auth/github" && req.method === "GET") {
    const state = crypto.randomBytes(16).toString("hex");
    const redirectUrl = buildGitHubAuthorizeUrl({
      clientId: GITHUB_CLIENT_ID,
      callbackUrl: GITHUB_OAUTH_CALLBACK_URL,
      state,
    });
    res.writeHead(302, { Location: redirectUrl, "X-Correlation-Id": correlationId });
    return res.end();
  }

  if (url.pathname === "/api/v1/auth/me" && req.method === "GET") {
    const auth = req.headers.authorization || "";
    const token = auth.startsWith("Bearer ") ? auth.slice(7) : null;
    if (!token) {
      return sendJson(
        res,
        401,
        {
          type: "https://deploycore.local/errors/unauthorized",
          title: "Unauthorized",
          status: 401,
          detail: "Missing Bearer JWT token",
          correlation_id: correlationId,
        },
        correlationId
      );
    }
    try {
      const claims = verifyAccessToken(token, publicKey);
      return sendJson(res, 200, { user: claims }, correlationId);
    } catch (err) {
      return sendJson(
        res,
        401,
        {
          type: "https://deploycore.local/errors/unauthorized",
          title: "Unauthorized",
          status: 401,
          detail: err.message,
          correlation_id: correlationId,
        },
        correlationId
      );
    }
  }

  return sendJson(
    res,
    404,
    {
      type: "https://deploycore.local/errors/not-found",
      title: "Not Found",
      status: 404,
      detail: `Route not found: ${url.pathname}`,
      correlation_id: correlationId,
    },
    correlationId
  );
});

server.listen(PORT, () => {
  logEvent("info", `control-api listening on :${PORT}`, crypto.randomUUID());
});

export { server, publicKey, privateKey };
