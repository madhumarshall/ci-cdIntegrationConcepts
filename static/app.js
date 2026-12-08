const state = {
  catalog: null,
  tracks: {},
  track: "foundations",
  group: "__all__",
  topics: [],
  index: 0,
  progress: {studied: {}, reviewed: {}}
};

const byId = id => document.getElementById(id);

async function request(path, options = {}) {
  const response = await fetch(path, options);
  if (!response.ok) throw new Error((await response.text()) || response.statusText);
  return response.json();
}

function toast(message) {
  const element = byId("toast");
  element.textContent = message;
  element.classList.add("show");
  setTimeout(() => element.classList.remove("show"), 1800);
}

function filterTopics() {
  const query = byId("search").value.trim().toLowerCase();
  return state.catalog.topics.filter(topic =>
    topic.track === state.track &&
    (state.group === "__all__" || topic.group === state.group) &&
    (!query || `${topic.title} ${topic.group} ${topic.concept} ${topic.usage} ${topic.interview}`.toLowerCase().includes(query))
  );
}

function renderTopics() {
  state.topics = filterTopics();
  state.index = Math.min(state.index, Math.max(0, state.topics.length - 1));
  byId("topics").replaceChildren(...state.topics.map((topic, index) => {
    const key = `${topic.track}:${topic.id}`;
    const button = document.createElement("button");
    button.className = `topic ${index === state.index ? "active" : ""}`;
    button.textContent = `${state.progress.studied[key] ? "✓ " : ""}${topic.title}`;
    button.onclick = () => { state.index = index; renderTopics(); };
    return button;
  }));
  const studied = state.topics.filter(topic => state.progress.studied[`${topic.track}:${topic.id}`]).length;
  byId("progress").textContent = `${studied}/${state.topics.length} studied in this view`;
  renderLesson();
}

function renderLesson() {
  const topic = state.topics[state.index];
  if (!topic) {
    byId("empty-state").hidden = false;
    byId("lesson-content").hidden = true;
    byId("topic-position").textContent = "No results";
    document.title = "No matching topic - CI/CD Engineering Academy";
    return;
  }
  byId("empty-state").hidden = true;
  byId("lesson-content").hidden = false;
  const interview = topic.track === "interview";
  byId("label-concept").textContent = interview ? "Interview question" : "Concept";
  byId("label-usage").textContent = interview ? "Strong answer" : "How it is used";
  byId("label-caution").textContent = interview ? "Common trap" : "Production caution";
  byId("label-interview").textContent = interview ? "Answer pattern" : "Interview angle";
  byId("label-example").textContent = interview ? "Follow-up question" : "Pipeline, CLI or IaC example";
  byId("level").textContent = topic.level;
  byId("track-pill").textContent = state.tracks[topic.track].title;
  byId("topic-position").textContent = `Topic ${state.index + 1} of ${state.topics.length}`;
  byId("group-title").textContent = topic.group;
  byId("title").textContent = topic.title;
  byId("quick-what").textContent = firstSentence(topic.concept);
  byId("quick-how").textContent = firstSentence(topic.usage);
  byId("quick-where").textContent = `${state.tracks[topic.track].title} -> ${topic.group}`;
  byId("quick-avoid").textContent = firstSentence(topic.caution);
  byId("concept").textContent = topic.concept;
  byId("usage").textContent = topic.usage;
  byId("caution").textContent = topic.caution;
  byId("interview").textContent = topic.interview;
  byId("example").textContent = topic.example;
  byId("commands").textContent = topic.commands.length
    ? topic.commands.map(command => `$ ${command}`).join("\n")
    : interview ? "Use the follow-up question to practice explanation depth." : "No separate command block for this topic.";
  byId("copy-commands").disabled = !topic.commands.length;
  byId("official-source").href = topic.source;
  byId("official-source").textContent = "Open official reference";
  byId("previous").disabled = state.index === 0;
  byId("next").disabled = state.index >= state.topics.length - 1;
  document.title = `${topic.title} - CI/CD Engineering Academy`;
}

function updateGroups() {
  const groups = [...new Set(state.catalog.topics.filter(topic => topic.track === state.track).map(topic => topic.group))];
  byId("group").replaceChildren(...[["__all__", "All groups"], ...groups.map(group => [group, group])].map(([value, label]) => {
    const option = document.createElement("option");
    option.value = value;
    option.textContent = label;
    return option;
  }));
  state.group = "__all__";
  state.index = 0;
  byId("track-note").textContent = state.tracks[state.track].summary;
}

function firstSentence(text) {
  const match = String(text).trim().match(/^(.+?[.!?])(?:\s|$)/);
  return match ? match[1] : String(text).trim();
}

function clearFilters() {
  byId("search").value = "";
  state.group = "__all__";
  byId("group").value = "__all__";
  state.index = 0;
  renderTopics();
}

async function start() {
  const [catalog, progress] = await Promise.all([request("/api/catalog"), request("/api/progress")]);
  state.catalog = catalog;
  state.tracks = catalog.tracks;
  state.progress = progress;
  byId("track").replaceChildren(...Object.entries(state.tracks).map(([id, track]) => {
    const option = document.createElement("option");
    option.value = id;
    option.textContent = track.title;
    return option;
  }));
  updateGroups();
  renderTopics();
}

byId("track").onchange = event => {
  state.track = event.target.value;
  updateGroups();
  renderTopics();
};
byId("group").onchange = event => { state.group = event.target.value; state.index = 0; renderTopics(); };
byId("search").oninput = () => { state.index = 0; renderTopics(); };
byId("clear-filters").onclick = clearFilters;
byId("empty-clear").onclick = clearFilters;
byId("previous").onclick = () => { if (state.index > 0) { state.index--; renderTopics(); } };
byId("next").onclick = () => { if (state.index < state.topics.length - 1) { state.index++; renderTopics(); } };
byId("copy").onclick = async () => {
  const topic = state.topics[state.index];
  if (!topic) return;
  await navigator.clipboard.writeText(topic.example);
  toast("Example copied");
};
byId("copy-commands").onclick = async () => {
  const topic = state.topics[state.index];
  if (!topic) return;
  await navigator.clipboard.writeText(topic.commands.join("\n"));
  toast("Commands copied");
};
byId("studied").onclick = async () => {
  const topic = state.topics[state.index];
  if (!topic) return;
  state.progress = await request("/api/studied", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({track: topic.track, topicId: topic.id})
  });
  renderTopics();
  toast("Studied progress recorded");
};
byId("record-review").onclick = async () => {
  const topic = state.topics[state.index];
  if (!topic) return;
  state.progress = await request("/api/reviewed", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({track: topic.track, topicId: topic.id, rating: Number(byId("rating").value)})
  });
  toast("Self-review recorded");
};

function renderLatestUpdates(items) {
  const cards = items.map(item => {
    const card = document.createElement("article");
    card.className = `latest-card ${item.online ? "online" : "fallback"}`;
    const heading = document.createElement("h3");
    const link = document.createElement("a");
    link.href = item.url; link.target = "_blank"; link.rel = "noopener"; link.textContent = item.title;
    heading.append(link);
    const status = document.createElement("strong");
    status.textContent = item.online ? "ONLINE" : "FALLBACK";
    const checked = document.createElement("p");
    checked.textContent = `Checked at: ${item.checkedAt || "not checked yet"}${item.fallbackSource ? ` · ${item.fallbackSource}` : ""}`;
    const changed = document.createElement("p");
    changed.textContent = `What changed: ${item.whatChanged || "No update signal available."}`;
    const why = document.createElement("p");
    why.textContent = `Why it matters: ${item.why}`;
    const next = document.createElement("p");
    next.textContent = `Learn next: ${item.learnNext}`;
    card.append(heading, status, checked, changed, why, next);
    if (item.error) { const error = document.createElement("small"); error.textContent = `Fallback detail: ${item.error}`; card.append(error); }
    if (item.limitation) { const limit = document.createElement("small"); limit.textContent = item.limitation; card.append(limit); }
    return card;
  });
  byId("latest-results").replaceChildren(...cards);
}

byId("latest-updates").onclick = async () => {
  const dialog = byId("latest-dialog");
  try { renderLatestUpdates(await request("/api/latest-updates")); dialog.showModal(); }
  catch (error) { toast(error.message); }
};
byId("close-latest").onclick = () => byId("latest-dialog").close();
byId("refresh-latest").onclick = async () => {
  const button = byId("refresh-latest");
  button.disabled = true; button.textContent = "Checking…";
  try { renderLatestUpdates(await request("/api/latest-updates/refresh", {method:"POST", headers:{"Content-Type":"application/json"}, body:"{}"})); }
  catch (error) { toast(error.message); }
  finally { button.disabled = false; button.textContent = "Check official URLs"; }
};

byId("quit").onclick = async () => {
  try { await request("/api/quit", {method: "POST"}); } catch (_) {}
  document.body.innerHTML = "<main style='display:block;padding:10vh;text-align:center'><h1>Academy closed</h1><p>You can close this tab.</p></main>";
};

start().catch(error => toast(error.message));
