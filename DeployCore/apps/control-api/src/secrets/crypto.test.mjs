import test from "node:test";
import assert from "node:assert/strict";
import { encryptSecret, decryptSecret, generateMasterKey } from "./crypto.mjs";

test("C6 encrypts and decrypts secrets using AES-256-GCM envelope encryption", () => {
  const masterKey = generateMasterKey();
  const plaintext = "postgres://admin:super-secret@db:5432/app";
  const env = encryptSecret(plaintext, masterKey);

  // Ciphertext must never contain plaintext
  assert.ok(!JSON.stringify(env).includes("super-secret"));
  assert.equal(decryptSecret(env, masterKey), plaintext);
});

test("C6 rejects tampered ciphertext", () => {
  const masterKey = generateMasterKey();
  const env = encryptSecret("my-api-key-12345", masterKey);
  const ctBuf = Buffer.from(env.ciphertext, "base64");
  ctBuf[0] ^= 0xff;
  env.ciphertext = ctBuf.toString("base64");

  assert.throws(() => decryptSecret(env, masterKey));
});

test("C6 rejects wrong master key", () => {
  const env = encryptSecret("top-secret", generateMasterKey());
  assert.throws(() => decryptSecret(env, generateMasterKey()));
});
