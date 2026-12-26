// Tool policy of the bus arm: the five agents may read, and use the three bus tools. Nothing that can write a file or run a command
// (so no agent can write a bus-owned file directly), no session reading (an agent must not answer from an old session), no agent-to-agent send.
export function toolPolicy() {
  return {
    deny: ["write", "edit", "apply_patch", "exec", "process", "sessions_send", "sessions_spawn", "sessions_history", "sessions_search", "sessions_list"],
    alsoAllow: ["read", "bus_publish", "bus_read", "bus_finish"],
    agentToAgent: { send: [] },
  };
}
