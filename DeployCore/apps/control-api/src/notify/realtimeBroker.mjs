/**
 * C8 — Realtime & Notifications (Wave 2)
 * Tenant-scoped SSE pub/sub broker: subscribers only ever receive events
 * matching BOTH their org_id and project_id.
 */

export class RealtimeBroker {
  constructor() {
    this.subscribers = new Map(); // key: `${orgId}:${projectId}` -> Set<fn>
  }

  subscribe({ orgId, projectId }, listener) {
    if (!orgId || !projectId || typeof listener !== "function") {
      throw new Error("orgId, projectId, and listener function are required");
    }
    const key = `${orgId}:${projectId}`;
    if (!this.subscribers.has(key)) {
      this.subscribers.set(key, new Set());
    }
    this.subscribers.get(key).add(listener);
    return () => {
      const set = this.subscribers.get(key);
      if (set) {
        set.delete(listener);
        if (set.size === 0) this.subscribers.delete(key);
      }
    };
  }

  publish(event) {
    if (!event?.org_id || !event?.project_id) {
      return 0;
    }
    const key = `${event.org_id}:${event.project_id}`;
    const listeners = this.subscribers.get(key);
    if (!listeners) {
      return 0;
    }
    const sseFrame = `event: ${event.type}\ndata: ${JSON.stringify(event)}\n\n`;
    for (const listener of listeners) {
      listener(sseFrame, event);
    }
    return listeners.size;
  }
}
