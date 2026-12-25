/**
 * C2 — Identity & Session (Wave 1)
 * RS256 JWT signing/verification + GitHub OAuth 2.0 authorization URL builder.
 * Uses only Node.js built-in crypto so it runs with zero external dependencies.
 */
import crypto from "node:crypto";

const ACCESS_TOKEN_TTL_SECONDS = 15 * 60; // 15 minutes (per SRS FR1.1)

function base64UrlEncode(input) {
  return Buffer.from(input).toString("base64url");
}

function base64UrlDecode(input) {
  return Buffer.from(input, "base64url").toString("utf8");
}

export function generateSigningKeyPair() {
  return crypto.generateKeyPairSync("rsa", {
    modulusLength: 2048,
    publicKeyEncoding: { type: "spki", format: "pem" },
    privateKeyEncoding: { type: "pkcs8", format: "pem" },
  });
}

export function signAccessToken(payload, privateKeyPem, ttlSeconds = ACCESS_TOKEN_TTL_SECONDS) {
  const now = Math.floor(Date.now() / 1000);
  const header = { alg: "RS256", typ: "JWT" };
  const body = {
    ...payload,
    iat: now,
    exp: now + ttlSeconds,
  };
  const data = `${base64UrlEncode(JSON.stringify(header))}.${base64UrlEncode(JSON.stringify(body))}`;
  const signature = crypto.sign("RSA-SHA256", Buffer.from(data), privateKeyPem).toString("base64url");
  return `${data}.${signature}`;
}

export function verifyAccessToken(token, publicKeyPem) {
  if (typeof token !== "string") {
    throw new Error("Invalid token");
  }
  const parts = token.split(".");
  if (parts.length !== 3) {
    throw new Error("Malformed JWT");
  }
  const [headerB64, bodyB64, sigB64] = parts;
  const header = JSON.parse(base64UrlDecode(headerB64));
  if (header.alg !== "RS256") {
    throw new Error(`Unsupported JWT algorithm: ${header.alg}`);
  }
  const data = `${headerB64}.${bodyB64}`;
  const valid = crypto.verify(
    "RSA-SHA256",
    Buffer.from(data),
    publicKeyPem,
    Buffer.from(sigB64, "base64url")
  );
  if (!valid) {
    throw new Error("Invalid JWT signature");
  }
  const claims = JSON.parse(base64UrlDecode(bodyB64));
  const now = Math.floor(Date.now() / 1000);
  if (typeof claims.exp === "number" && claims.exp <= now) {
    throw new Error("JWT expired");
  }
  return claims;
}

export function buildGitHubAuthorizeUrl({ clientId, callbackUrl, state }) {
  const params = new URLSearchParams({
    client_id: clientId,
    redirect_uri: callbackUrl,
    scope: "read:user user:email repo",
    state,
  });
  return `https://github.com/login/oauth/authorize?${params.toString()}`;
}
