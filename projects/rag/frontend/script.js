const $ = (id) => document.getElementById(id);

const form = $("form");
const input = $("question");
const send = $("send");
const messages = $("messages");
const scroll = $("scroll");
const book = $("book");
const pageImage = $("page");

let pageCount = 1;
let currentPage = 1;
let request = null; // The question being answered right now, if there is one.

/* ---------- Book ---------- */

function showPage(number, open = false) {
  currentPage = Math.min(Math.max(number, 1), pageCount);
  $("page-error").hidden = true;
  pageImage.hidden = false;
  pageImage.src = `/api/pages/${currentPage}.png`;
  pageImage.alt = `Page ${currentPage} of The Little Book of Deep Learning`;
  $("page-label").textContent = `Page ${currentPage} of ${pageCount}`;
  $("previous").disabled = currentPage === 1;
  $("next").disabled = currentPage === pageCount;
  markCurrentPage();

  // On small screens the book covers the chat, so it only opens when asked for.
  if (open && getComputedStyle($("close-book")).display !== "none") {
    book.classList.add("open");
    $("close-book").focus();
  }
}

function markCurrentPage() {
  for (const button of document.querySelectorAll(".cite")) {
    button.setAttribute("aria-current", Number(button.dataset.page) === currentPage);
  }
}

let openedFrom = null;
function closeBook() {
  book.classList.remove("open");
  if (openedFrom?.isConnected) openedFrom.focus();
}

pageImage.addEventListener("error", () => {
  pageImage.hidden = true;
  $("page-error").hidden = false;
});
$("previous").addEventListener("click", () => showPage(currentPage - 1));
$("next").addEventListener("click", () => showPage(currentPage + 1));
$("close-book").addEventListener("click", closeBook);
$("open-book").addEventListener("click", (event) => {
  openedFrom = event.currentTarget;
  showPage(currentPage, true);
});
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && book.classList.contains("open")) closeBook();
});

function pageButton(number, label = number) {
  const button = document.createElement("button");
  button.type = "button";
  button.className = "cite";
  button.dataset.page = number;
  button.textContent = label;
  button.setAttribute("aria-label", `Show page ${number}`);
  return button;
}

messages.addEventListener("click", (event) => {
  const button = event.target.closest(".cite");
  if (!button) return;
  openedFrom = button;
  showPage(Number(button.dataset.page), true);
});

/* ---------- Showing an answer ---------- */

// Matches code (left alone), then \[ \], \( \), $$ $$ and $ $ formulas.
const MATH = /(```[\s\S]*?```|`[^`\n]*`)|\\\[([\s\S]+?)\\\]|\\\(([\s\S]+?)\\\)|\$\$([\s\S]+?)\$\$|\$([^\s$](?:[^$\n]*[^\s$])?)\$/g;
// Matches a formula's placeholder, or text such as "page 42" and "pages 40, 42".
const SPECIAL = /\uE000(\d+)\uE001|\bpages?\s+\d+(?:(?:\s*(?:,|&|and|[-‑–])\s*)+\d+)*/gi;

function renderAnswer(element, text) {
  if (!window.marked || !window.DOMPurify || !window.katex) {
    element.textContent = text; // The display libraries did not load: show plain text.
    element.style.whiteSpace = "pre-wrap";
    return;
  }

  // Take the formulas out first, because Markdown would change their symbols.
  const formulas = [];
  const withoutMath = text.replace(MATH, (all, code, block1, inline1, block2, inline2) => {
    if (code) return code;
    const block = block1 ?? block2;
    formulas.push({ tex: block ?? inline1 ?? inline2, displayMode: block !== undefined });
    return `\uE000${formulas.length - 1}\uE001`;
  });

  element.innerHTML = DOMPurify.sanitize(marked.parse(withoutMath), {
    FORBID_TAGS: ["img", "style", "form", "input", "button"],
  });

  // Then put the formulas back and turn page numbers into buttons.
  const walker = document.createTreeWalker(element, NodeFilter.SHOW_TEXT);
  const textNodes = [];
  while (walker.nextNode()) textNodes.push(walker.currentNode);
  for (const node of textNodes) {
    if (!node.parentElement.closest("pre, code, a")) replaceSpecial(node, formulas);
  }
}

function replaceSpecial(node, formulas) {
  const text = node.data;
  const parts = [];
  let end = 0;
  for (const match of text.matchAll(SPECIAL)) {
    parts.push(text.slice(end, match.index));
    end = match.index + match[0].length;
    if (match[1] !== undefined) {
      const { tex, displayMode } = formulas[match[1]];
      const span = document.createElement("span");
      katex.render(tex, span, { displayMode, throwOnError: false });
      parts.push(span);
    } else {
      // Keep the words and commas, and make each real page number a button.
      for (const piece of match[0].split(/(\d+)/)) {
        const number = Number(piece);
        const isPage = /^\d+$/.test(piece) && number >= 1 && number <= pageCount;
        parts.push(isPage ? pageButton(number, piece) : piece);
      }
    }
  }
  if (parts.length) node.replaceWith(...parts, text.slice(end));
}

function addTurn(question) {
  const turn = document.createElement("article");
  turn.className = "turn";
  const heading = document.createElement("h2");
  heading.className = "question";
  heading.textContent = question;
  const answer = document.createElement("div");
  answer.className = "answer waiting";
  answer.textContent = "Searching the book…";
  turn.append(heading, answer);
  messages.append(turn);
  return { turn, answer };
}

function addPages(turn, pages) {
  const row = document.createElement("p");
  row.className = "pages";
  row.append("Pages searched", ...pages.map((page) => pageButton(page)));
  turn.append(row);
}

function addProblem(turn, question, message) {
  const problem = document.createElement("p");
  problem.className = "problem";
  const retry = document.createElement("button");
  retry.type = "button";
  retry.className = "quiet";
  retry.textContent = "Try again";
  retry.addEventListener("click", () => {
    if (request) return;
    turn.remove();
    ask(question);
  });
  problem.append(message, retry);
  turn.append(problem);
}

/* ---------- Asking a question ---------- */

// The server sends one JSON object per line. This gives them back one at a time.
async function* readLines(response) {
  const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
  let waiting = "";
  while (true) {
    const { value, done } = await reader.read();
    if (done) return;
    const lines = (waiting + value).split("\n");
    waiting = lines.pop();
    for (const line of lines) if (line) yield JSON.parse(line);
  }
}

const isAtBottom = () => scroll.scrollHeight - scroll.scrollTop - scroll.clientHeight < 80;

async function ask(question) {
  const controller = new AbortController();
  request = controller;
  send.textContent = "Stop";
  $("welcome").hidden = true;
  $("clear").hidden = false;
  $("status").textContent = "Searching the book";

  const { turn, answer } = addTurn(question);
  scroll.scrollTop = scroll.scrollHeight;

  let text = "";
  let pages = [];
  let problem = "";
  let finished = false;
  let drawing = 0;

  const draw = () => {
    drawing = 0;
    // Follow the answer down, unless the reader has scrolled up.
    const following = isAtBottom();
    answer.classList.remove("waiting");
    renderAnswer(answer, text);
    if (following) scroll.scrollTop = scroll.scrollHeight;
  };

  try {
    const response = await fetch("/api/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question }),
      signal: controller.signal,
    });
    if (!response.ok) throw new Error(`Server replied ${response.status}`);

    for await (const event of readLines(response)) {
      if (event.pages) pages = event.pages;
      if (event.text) {
        text += event.text;
        drawing ||= requestAnimationFrame(draw);
      }
      if (event.error) problem = event.error;
      if (event.done) finished = true;
    }
    if (!finished && !problem) problem = "The answer was cut off.";
  } catch (error) {
    if (controller.signal.aborted) problem = "Stopped.";
    else {
      console.error(error);
      problem = "The server did not reply. Check the terminal where it is running.";
    }
  }

  cancelAnimationFrame(drawing);
  if (request === controller) {
    request = null;
    send.textContent = "Ask";
  }
  if (!turn.isConnected) return; // The chat was cleared while this was loading.

  if (text) draw();
  else answer.remove();
  const following = isAtBottom();
  if (finished && pages.length) addPages(turn, pages);
  if (problem) addProblem(turn, question, problem);
  $("status").textContent = problem || "Answer ready";

  const firstCited = answer.querySelector(".cite");
  if (firstCited) showPage(Number(firstCited.dataset.page));
  else markCurrentPage();
  if (following) scroll.scrollTop = scroll.scrollHeight;
}

function resizeInput() {
  input.style.height = "auto";
  input.style.height = `${input.scrollHeight}px`;
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  if (request) return request.abort();
  const question = input.value.trim();
  if (!question) return input.focus();
  input.value = "";
  resizeInput();
  ask(question);
});

input.addEventListener("input", resizeInput);
input.addEventListener("keydown", (event) => {
  // Enter sends, Shift+Enter starts a new line.
  if (event.key !== "Enter" || event.shiftKey || event.isComposing) return;
  event.preventDefault();
  if (!request) form.requestSubmit();
});

$("examples").addEventListener("click", (event) => {
  const button = event.target.closest("button");
  if (button && !request) ask(button.textContent);
});

$("clear").addEventListener("click", () => {
  request?.abort();
  messages.replaceChildren();
  $("welcome").hidden = false;
  $("clear").hidden = true;
  input.focus();
});

/* ---------- Start ---------- */

showPage(1);
fetch("/api/book")
  .then((response) => response.json())
  .then((info) => {
    pageCount = info.pages;
    showPage(currentPage);
  })
  .catch(console.error);
