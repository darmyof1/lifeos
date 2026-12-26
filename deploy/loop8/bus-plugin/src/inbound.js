// The host's message_received hook: remembers the newest CEO message ID per session, so a bus call in that session carries the host's ID.
export function createInboundHandler(store) {
  return function onMessage(event, ctx) {
    try {
      const sessionKey = ctx?.sessionKey ?? event?.sessionKey;
      const id = event?.messageId;
      if (!sessionKey || id === undefined || id === null || id === "") return;
      store.recordInbound(String(sessionKey), String(id));
    } catch { /* an observer never breaks message delivery */ }
  };
}
