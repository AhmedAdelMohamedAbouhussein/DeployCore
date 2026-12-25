/**
 * C6 — Secrets Service Crypto Core (Wave 1)
 * Implements AES-256-GCM envelope encryption (NIST SP 800-38D):
 *   1. Generate a random 256-bit Data Encryption Key (DEK) per secret.
 *   2. Encrypt the plaintext with AES-256-GCM and a random 96-bit IV.
 *   3. Wrap (encrypt) the DEK with the master Key Encryption Key (KEK).
 * Tampering with ciphertext, IV, auth tag, or wrapped DEK fails decryption.
 */
import crypto from "node:crypto";

const ALGO = "aes-256-gcm";
const KEY_BYTES = 32;
const IV_BYTES = 12;

function validateKey(key, label) {
  if (!Buffer.isBuffer(key) || key.length !== KEY_BYTES) {
    throw new Error(`${label} must be a 32-byte Buffer`);
  }
}

export function generateMasterKey() {
  return crypto.randomBytes(KEY_BYTES);
}

export function parseMasterKeyBase64(b64) {
  const buf = Buffer.from(String(b64 || ""), "base64");
  validateKey(buf, "SECRETS_MASTER_KEY");
  return buf;
}

export function encryptSecret(plaintext, masterKey, keyVersion = 1) {
  validateKey(masterKey, "masterKey");
  if (typeof plaintext !== "string") {
    throw new Error("plaintext must be a string");
  }

  // 1. Unique DEK per secret
  const dek = crypto.randomBytes(KEY_BYTES);

  // 2. Encrypt secret value with DEK
  const iv = crypto.randomBytes(IV_BYTES);
  const cipher = crypto.createCipheriv(ALGO, dek, iv);
  const ciphertext = Buffer.concat([cipher.update(plaintext, "utf8"), cipher.final()]);
  const authTag = cipher.getAuthTag();

  // 3. Wrap DEK with master KEK
  const wrapIv = crypto.randomBytes(IV_BYTES);
  const wrapCipher = crypto.createCipheriv(ALGO, masterKey, wrapIv);
  const wrappedDek = Buffer.concat([wrapCipher.update(dek), wrapCipher.final()]);
  const wrapTag = wrapCipher.getAuthTag();

  // Zero out raw DEK buffer
  dek.fill(0);

  return {
    key_version: keyVersion,
    iv: iv.toString("base64"),
    ciphertext: ciphertext.toString("base64"),
    auth_tag: authTag.toString("base64"),
    wrap_iv: wrapIv.toString("base64"),
    wrapped_dek: wrappedDek.toString("base64"),
    wrap_tag: wrapTag.toString("base64"),
  };
}

export function decryptSecret(envelope, masterKey) {
  validateKey(masterKey, "masterKey");
  if (!envelope || typeof envelope !== "object") {
    throw new Error("envelope object is required");
  }

  // 1. Unwrap DEK with master KEK
  const unwrapDecipher = crypto.createDecipheriv(
    ALGO,
    masterKey,
    Buffer.from(envelope.wrap_iv, "base64")
  );
  unwrapDecipher.setAuthTag(Buffer.from(envelope.wrap_tag, "base64"));
  const dek = Buffer.concat([
    unwrapDecipher.update(Buffer.from(envelope.wrapped_dek, "base64")),
    unwrapDecipher.final(),
  ]);

  try {
    // 2. Decrypt secret value with DEK
    const decipher = crypto.createDecipheriv(
      ALGO,
      dek,
      Buffer.from(envelope.iv, "base64")
    );
    decipher.setAuthTag(Buffer.from(envelope.auth_tag, "base64"));
    const plaintext = Buffer.concat([
      decipher.update(Buffer.from(envelope.ciphertext, "base64")),
      decipher.final(),
    ]);
    return plaintext.toString("utf8");
  } finally {
    dek.fill(0);
  }
}
