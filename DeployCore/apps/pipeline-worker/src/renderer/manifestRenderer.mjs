/**
 * D5 — Manifest Renderer (Wave 1)
 * Pure, deterministic generator: ProjectConfig v1 + imageUri -> Kubernetes YAML.
 * Enforces restricted Pod Security (non-root, drop ALL caps), default-deny NetworkPolicy,
 * zero-downtime rolling updates (maxUnavailable: 0), and tenant labels for O1/O2.
 */

function assertString(value, field) {
  if (typeof value !== "string" || value.trim() === "") {
    throw new Error(`Invalid or missing field: ${field}`);
  }
}

function assertPositiveInt(value, field) {
  if (!Number.isInteger(value) || value < 1) {
    throw new Error(`Field ${field} must be a positive integer`);
  }
}

/**
 * Validates the subset of ProjectConfig v1 required to render manifests.
 */
export function validateConfig(config, imageUri) {
  if (!config || typeof config !== "object") {
    throw new Error("ProjectConfig object is required");
  }
  assertString(config.project_id, "project_id");
  assertString(config.org_id, "org_id");
  assertString(config.name, "name");
  assertString(config.namespace, "namespace");
  if (!/^app-[a-z0-9-]+$/.test(config.namespace)) {
    throw new Error(`Namespace must match ^app-[a-z0-9-]+$: got ${config.namespace}`);
  }
  assertString(imageUri, "imageUri");
  assertPositiveInt(config.runtime?.port, "runtime.port");
  assertPositiveInt(config.scaling?.replicas, "scaling.replicas");
  assertString(config.health_check?.path, "health_check.path");
  if (!config.health_check.path.startsWith("/")) {
    throw new Error("health_check.path must start with '/'");
  }
}

/**
 * Renders a deterministic, multi-document Kubernetes YAML bundle.
 */
export function renderManifests(config, imageUri, options = {}) {
  validateConfig(config, imageUri);

  const release = options.release || "initial";
  const quotaCpu = options.quotaCpu || "2";
  const quotaMemory = options.quotaMemory || "4Gi";
  const envKeys = Array.isArray(config.runtime?.env_keys)
    ? [...new Set(config.runtime.env_keys)].sort()
    : [];

  const ns = config.namespace;
  const app = config.name;
  const org = config.org_id;
  const project = config.project_id;
  const port = config.runtime.port;
  const replicas = config.scaling.replicas;
  const cpuReq = config.scaling.cpu_request || "100m";
  const cpuLim = config.scaling.cpu_limit || "500m";
  const memReq = config.scaling.memory_request || "128Mi";
  const memLim = config.scaling.memory_limit || "512Mi";
  const probePath = config.health_check.path;
  const initialDelay = config.health_check.initial_delay_seconds ?? 10;
  const timeoutSeconds = config.health_check.timeout_seconds ?? 2;

  const docs = [];

  // 1. Tenant Namespace (with restricted Pod Security Standards + O1/O2 labels)
  docs.push(
`apiVersion: v1
kind: Namespace
metadata:
  name: ${ns}
  labels:
    app.kubernetes.io/managed-by: deploycore
    deploycore.io/org: "${org}"
    deploycore.io/project: "${project}"
    pod-security.kubernetes.io/enforce: restricted
    pod-security.kubernetes.io/audit: restricted
    pod-security.kubernetes.io/warn: restricted`
  );

  // 2. ResourceQuota
  docs.push(
`apiVersion: v1
kind: ResourceQuota
metadata:
  name: ${app}-quota
  namespace: ${ns}
spec:
  hard:
    limits.cpu: "${quotaCpu}"
    limits.memory: "${quotaMemory}"
    pods: "10"`
  );

  // 3. Default-deny NetworkPolicy (ingress only from Traefik, egress only DNS + HTTPS)
  docs.push(
`apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny-isolation
  namespace: ${ns}
spec:
  podSelector: {}
  policyTypes:
    - Ingress
    - Egress
  ingress:
    - from:
        - namespaceSelector:
            matchLabels:
              kubernetes.io/metadata.name: kube-system
      ports:
        - protocol: TCP
          port: ${port}
  egress:
    - to:
        - namespaceSelector:
            matchLabels:
              kubernetes.io/metadata.name: kube-system
      ports:
        - protocol: UDP
          port: 53
        - protocol: TCP
          port: 53
    - ports:
        - protocol: TCP
          port: 443`
  );

  // Build env block referencing Secret keys (values never embedded in manifests)
  const envBlock =
    envKeys.length > 0
      ? `\n          env:\n${envKeys
          .map(
            (key) => `            - name: ${key}
              valueFrom:
                secretKeyRef:
                  name: ${app}-secrets
                  key: ${key}`
          )
          .join("\n")}`
      : "";

  // 4. Deployment (zero-downtime rolling update, non-root, read-only root fs)
  docs.push(
`apiVersion: apps/v1
kind: Deployment
metadata:
  name: ${app}
  namespace: ${ns}
  labels:
    app.kubernetes.io/name: ${app}
    app.kubernetes.io/managed-by: deploycore
    deploycore.io/org: "${org}"
    deploycore.io/project: "${project}"
    deploycore.io/release: "${release}"
spec:
  replicas: ${replicas}
  revisionHistoryLimit: 5
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1
      maxUnavailable: 0
  selector:
    matchLabels:
      app.kubernetes.io/name: ${app}
  template:
    metadata:
      labels:
        app.kubernetes.io/name: ${app}
        deploycore.io/org: "${org}"
        deploycore.io/project: "${project}"
        deploycore.io/release: "${release}"
    spec:
      automountServiceAccountToken: false
      securityContext:
        runAsNonRoot: true
        runAsUser: 1000
        fsGroup: 1000
        seccompProfile:
          type: RuntimeDefault
      containers:
        - name: app
          image: ${imageUri}
          imagePullPolicy: IfNotPresent
          ports:
            - name: http
              containerPort: ${port}
              protocol: TCP
          securityContext:
            allowPrivilegeEscalation: false
            readOnlyRootFilesystem: true
            capabilities:
              drop:
                - ALL
          resources:
            requests:
              cpu: "${cpuReq}"
              memory: "${memReq}"
            limits:
              cpu: "${cpuLim}"
              memory: "${memLim}"
          readinessProbe:
            httpGet:
              path: ${probePath}
              port: http
            initialDelaySeconds: ${initialDelay}
            periodSeconds: 5
            timeoutSeconds: ${timeoutSeconds}
            failureThreshold: 3
          livenessProbe:
            httpGet:
              path: ${probePath}
              port: http
            initialDelaySeconds: ${initialDelay + 5}
            periodSeconds: 10
            timeoutSeconds: ${timeoutSeconds}
            failureThreshold: 3
          volumeMounts:
            - name: tmp
              mountPath: /tmp${envBlock}
      volumes:
        - name: tmp
          emptyDir: {}`
  );

  // 5. Service
  docs.push(
`apiVersion: v1
kind: Service
metadata:
  name: ${app}
  namespace: ${ns}
  labels:
    app.kubernetes.io/name: ${app}
    deploycore.io/org: "${org}"
    deploycore.io/project: "${project}"
spec:
  type: ClusterIP
  selector:
    app.kubernetes.io/name: ${app}
  ports:
    - name: http
      port: 80
      targetPort: http
      protocol: TCP`
  );

  // 6. Ingress (optional host)
  if (config.ingress?.host) {
    const tlsEnabled = config.ingress.tls !== false;
    const tlsAnnotation = tlsEnabled
      ? `\n    cert-manager.io/cluster-issuer: letsencrypt-prod`
      : "";
    const tlsBlock = tlsEnabled
      ? `\n  tls:\n    - hosts:\n        - ${config.ingress.host}\n      secretName: ${app}-tls`
      : "";

    docs.push(
`apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: ${app}
  namespace: ${ns}
  annotations:
    traefik.ingress.kubernetes.io/router.entrypoints: ${tlsEnabled ? "websecure" : "web"}${tlsAnnotation}
spec:
  ingressClassName: traefik${tlsBlock}
  rules:
    - host: ${config.ingress.host}
      http:
        paths:
          - path: /
            pathType: Prefix
            backend:
              service:
                name: ${app}
                port:
                  name: http`
    );
  }

  return docs.join("\n---\n") + "\n";
}
