import test from "node:test";
import assert from "node:assert/strict";
import {
  generateSigningKeyPair,
  signAccessToken,
  verifyAccessToken,
  buildGitHubAuthorizeUrl,
} from "./jwt.mjs";

test("C2 signs and verifies RS256 access tokens", () => {
  const { publicKey, privateKey } = generateSigningKeyPair();
  const token = signAccessToken(
    { sub: "user-123", org_id: "org-456", role: "Owner" },
    privateKey
  );
  const claims = verifyAccessToken(token, publicKey);
  assert.equal(claims.sub, "user-123");
  assert.equal(claims.org_id, "org-456");
  assert.equal(claims.role, "Owner");
});

test("C2 rejects expired RS256 tokens", () => {
  const { publicKey, privateKey } = generateSigningKeyPair();
  const token = signAccessToken({ sub: "user-123" }, privateKey, -5);
  assert.throws(() => verifyAccessToken(token, publicKey), /expired/);
});

test("C2 builds valid GitHub OAuth authorize URL", () => {
  const url = buildGitHubAuthorizeUrl({
    clientId: "test-client",
    callbackUrl: "http://localhost:4000/api/v1/auth/github/callback",
    state: "abc123",
  });
  assert.match(url, /^https:\/\/github\.com\/login\/oauth\/authorize\?/);
  assert.match(url, /client_id=test-client/);
  assert.match(url, /state=abc123/);
});
