const $ = s => document.querySelector(s);
const esc = s => String(s).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
const pages = {dashboard:["🏠","Dashboard"],products:["📋","Products"],add:["➕","Add product"],stock:["🔁","Stock management"],sales:["🧾","Sales history"],settings:["⚙️","Settings"]};
let db = {products:[],sales:[],sold:0}, low = Number(localStorage.getItem("low") || 5);

$("nav").innerHTML = Object.entries(pages).map(([k,[i,n]]) => `<a href="#${k}" title="${n}"><b class="ic">${i}</b><span>${n}</span></a>`).join("");
const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
$("nav").insertAdjacentHTML("beforeend", '<i id="ind"></i>');
$("#toggle").onclick = () => document.body.classList.toggle("mini");
$("#help").onclick = () => $("#support").classList.toggle("open");

function toast(msg, bad) {
  const t = document.createElement("div");
  t.className = "toast" + (bad ? " bad" : ""); t.textContent = msg;
  // a modal dialog covers the page, so show the toast inside it
  ($("#modal").open ? $("#modal") : $("#toasts")).append(t);
  setTimeout(() => t.classList.add("bye"), 3200);
  setTimeout(() => t.remove(), 3500);
}
async function api(url, method = "GET", data) {
  const r = await fetch(url, {method, headers: {"Content-Type":"application/json"}, body: data && JSON.stringify(data)});
  const j = await r.json().catch(() => ({error:"Server error. Check the Flask terminal."}));
  if (!r.ok) throw Error(j.error);
  return j;
}
async function load() {
  try { db = await api("/api/data"); render(); }
  catch (e) { $("#view").innerHTML = "<p>Could not load your inventory. Check the database and reload.</p>"; toast(e.message, true); }
}

const status = q => q == 0 ? '<span class="tag out">Out of stock</span>' : q <= low ? '<span class="tag low">Low</span>' : '<span class="tag">In stock</span>';
const table = (head, rows) => `<div class="scroll"><table><tr>${head.map(h => `<th>${h}</th>`).join("")}</tr>${rows.join("") || `<tr><td colspan="${head.length}">Nothing here yet.</td></tr>`}</table></div>`;
const btn = (act, label, id, cls = "") => `<button class="${cls}" data-act="${act}" data-id="${id}">${label}</button>`;

function rows(list, stockOnly) {
  return table(["ID","Name","Code","Category","Qty","Status","Actions"], list.map(p => `<tr><td>${p.product_id}</td><td>${esc(p.product_name)}</td><td>${esc(p.product_code)}</td><td>${esc(p.category)}</td><td>${p.quantity}</td><td>${status(p.quantity)}</td><td>${
    stockOnly ? btn("add","Add stock",p.product_id) + " " + btn("remove","Remove stock",p.product_id)
    : btn("show","View",p.product_id) + " " + btn("edit","Edit",p.product_id) + " " + btn("delete","Delete",p.product_id,"danger")}</td></tr>`));
}
const fields = {product_name:"Product name",category:"Category",supplier_contact:"Supplier contact",supplier_email:"Supplier email",product_code:"Product code"};
const inputs = (p = {}) => Object.entries(fields).map(([k,l]) => `<label>${l}<input name="${k}" value="${esc(p[k] ?? "")}" required></label>`).join("");

function render() {
  const key = pages[location.hash.slice(1)] ? location.hash.slice(1) : "dashboard", P = db.products, v = $("#view");
  $("#title").textContent = pages[key][1];
  document.querySelectorAll("nav a").forEach(a => a.classList.toggle("on", a.hash == "#" + key));
  const on = $("nav a.on"); $("#ind").style.height = on.offsetHeight + "px"; $("#ind").style.transform = `translateY(${on.offsetTop}px)`;
  v.style.animation = "none"; v.offsetWidth; v.style.animation = "";
  if (key == "dashboard") {
    const cats = {}; P.forEach(p => cats[p.category] = (cats[p.category] || 0) + p.quantity);
    const max = Math.max(1, ...Object.values(cats));
    const lows = P.filter(p => p.quantity <= low);
    v.innerHTML = `<div class="cards">${[["Total products",P.length],["Total stock",P.reduce((s,p) => s + p.quantity, 0)],["Low stock alerts",lows.length],["Units sold",db.sold]].map(([l,n]) => `<div class="card">${l}<strong data-n="${n}">0</strong></div>`).join("")}</div>
      <div class="card"><h3>Stock by category</h3>${Object.entries(cats).map(([c,n]) => `<div class="bar"><span>${esc(c)}</span><i style="width:${n/max*100}%"></i><b>${n}</b></div>`).join("") || "Add a product to see the chart."}</div>
      <h3>Needs restocking</h3>${rows(lows, true)}`;
    v.querySelectorAll("[data-n]").forEach(el => { let i = calm ? 44 : 0; const step = () => { el.textContent = Math.round(el.dataset.n * ++i / 45); if (i < 45) requestAnimationFrame(step); }; step(); });
  } else if (key == "products") {
    v.innerHTML = `<div class="tools"><input id="q" placeholder="Search name, code or ID"><select id="cat"><option value="">All categories</option>${[...new Set(P.map(p => p.category))].map(c => `<option>${esc(c)}</option>`).join("")}</select></div><div id="list">${rows(P)}</div>`;
    v.querySelector(".tools").oninput = () => {
      const q = $("#q").value.toLowerCase(), c = $("#cat").value;
      $("#list").innerHTML = rows(P.filter(p => (!c || p.category == c) && `${p.product_name} ${p.product_code} ${p.product_id}`.toLowerCase().includes(q)));
    };
  } else if (key == "add") {
    v.innerHTML = `<form class="card" style="max-width:520px;margin-top:20px">${inputs()}<label>Quantity<input name="quantity" type="number" min="1" required></label><button class="primary">Add product</button></form>`;
    submit(v.querySelector("form"), "/api/products", "POST");
  } else if (key == "stock") v.innerHTML = rows(P, true);
  else if (key == "sales") v.innerHTML = table(["Product","Quantity","Date"], db.sales.map(s => `<tr><td>${esc(s.product_name)}</td><td>${s.quantity}</td><td>${s.at}</td></tr>`));
  else {
    v.innerHTML = `<div class="card" style="max-width:420px;margin-top:20px"><label>Mark stock as low at or below <input id="low" type="number" min="0" value="${low}"></label></div>`;
    $("#low").onchange = e => { low = Number(e.target.value); localStorage.setItem("low", low); toast("Setting saved"); };
  }
}

function confirmTick() {
  document.body.insertAdjacentHTML("beforeend", '<div id="done" aria-hidden="true">✓</div>');
  const d = $("#done"); setTimeout(() => d.remove(), 1000);
}
function submit(form, url, method) {
  form.onsubmit = async e => {
    e.preventDefault();
    const b = form.querySelector(".primary"); b.disabled = true; const label = b.textContent; b.textContent = "Working…";
    try {
      const j = await api(typeof url == "function" ? url() : url, method, Object.fromEntries(new FormData(form)));
      $("#modal").close(); toast(j.message); confirmTick(); form.reset(); await load();
    } catch (err) { toast(err.message, true); }
    b.disabled = false; b.textContent = label;
  };
}
function open(title, content, ok) {
  $("#modal").innerHTML = `<form><h2>${title}</h2>${content}<div class="tools">${ok ? `<button class="primary">${ok}</button>` : ""}<button type="button" data-act="close">Close</button></div></form>`;
  $("#modal").showModal();
  return $("#modal form");
}
const info = p => `<p><b>${esc(p.product_name)}</b> ${status(p.quantity)}<br>Available: ${p.quantity}<br>Category: ${esc(p.category)}<br>Code: ${esc(p.product_code)}</p>`;

document.addEventListener("click", e => {
  const el = e.target.closest("[data-act]"); if (!el) return;
  const act = el.dataset.act, p = db.products.find(x => x.product_id == el.dataset.id), url = p && `/api/products/${p.product_id}`;
  if (act == "close") return $("#modal").close();
  if (act == "sell") {
    const f = open("Sell product", `<label>Product ID<input id="pid" inputmode="numeric" required autofocus></label><div id="info"></div><label>Quantity<input name="quantity" type="number" min="1" value="1" required></label>`, "Confirm sale");
    const found = () => db.products.find(x => x.product_id == $("#pid").value.trim());
    $("#pid").oninput = () => $("#info").innerHTML = found() ? info(found()) : "<p>No product with this ID yet.</p>";
    submit(f, () => `/api/products/${found()?.product_id ?? 0}/sell`, "POST");
  } else if (act == "show") open("Product details", info(p) + `<p>ID: ${p.product_id}<br>Supplier: ${esc(p.supplier_contact)}<br>${esc(p.supplier_email)}</p>`);
  else if (act == "edit") submit(open("Edit product", inputs(p), "Save changes"), url, "PUT");
  else if (act == "delete") submit(open("Delete product?", info(p) + "<p>This cannot be undone.</p>", "Delete product"), url, "DELETE");
  else submit(open(act == "add" ? "Add stock" : "Remove stock", info(p) + '<label>Quantity<input name="quantity" type="number" min="1" required></label>', act == "add" ? "Add stock" : "Remove stock"), `${url}/${act}`, "POST");
});

// close Help on outside click or Escape
document.addEventListener("click", e => { if (!e.target.closest("#support, #help")) $("#support").classList.remove("open"); });
document.addEventListener("keydown", e => { if (e.key == "Escape") $("#support").classList.remove("open"); });
addEventListener("hashchange", () => {
  $("#view").classList.add("leave");
  setTimeout(() => { render(); $("#view").classList.remove("leave"); }, calm ? 0 : 140);
});
// dark mode, stock health chart, recent sales, sorting, CSV export, shortcut, sale preview
$("nav").insertAdjacentHTML("afterend", '<button id="theme" title="Dark mode">🌓<span>Dark mode</span></button>');
const saved = k => { try { return localStorage.getItem(k); } catch { return null; } };
document.body.classList.toggle("dark", saved("dark") == "1");
$("#theme").onclick = () => { const on = document.body.classList.toggle("dark"); try { localStorage.setItem("dark", on ? "1" : "0"); } catch {} };

const baseRender = render;
render = function () {
  baseRender();
  const v = $("#view"), page = location.hash.slice(1) || "dashboard";
  if (page == "dashboard") {
    ["products","stock","stock","sales"].forEach((to, i) => {
      const c = v.querySelectorAll(".cards .card")[i];
      c.classList.add("link"); c.tabIndex = 0; c.onclick = () => location.hash = to;
      c.onkeydown = e => { if (e.key == "Enter") c.click(); };
    });
    const P = db.products, n = P.length || 1;
    const out = P.filter(p => p.quantity == 0).length, few = P.filter(p => p.quantity > 0 && p.quantity <= low).length, ok = P.length - out - few;
    const a = ok / n * 100, b = a + few / n * 100;
    v.querySelector(".cards").insertAdjacentHTML("afterend", `<div class="pair"><div class="card"><h3>Stock health</h3><div class="donut" style="background:${P.length ? `conic-gradient(#22c55e 0 ${a}%,#f59e0b 0 ${b}%,#ef4444 0)` : "var(--line)"}"><b>${Math.round(a)}%</b></div><p>🟢 In stock ${ok} · 🟠 Low ${few} · 🔴 Out ${out}</p></div>
      <div class="card"><h3>Recent sales</h3>${db.sales.slice(0, 5).map(s => `<p>🧾 <b>${esc(s.product_name)}</b> × ${s.quantity}<br><small>${esc(s.at)}</small></p>`).join("") || "<p>No sales yet. Press S to sell a product.</p>"}</div></div>`);
  }
  if (page == "products" || page == "sales") v.insertAdjacentHTML("afterbegin", '<div class="tools"><button id="csv">⬇ Export CSV</button></div>');
  if ($("#csv")) $("#csv").onclick = () => exportCsv(page == "sales" ? db.sales : db.products, page);
};
function exportCsv(list, name) {
  if (!list.length) return toast("Nothing to export yet", true);
  // leading quote stops spreadsheet apps running a cell as a formula
  const cell = x => `"${String(x).replace(/^[=+\-@]/, "'$&").replace(/"/g, '""')}"`;
  const text = [Object.keys(list[0]), ...list.map(Object.values)].map(r => r.map(cell).join(",")).join("\n");
  const link = Object.assign(document.createElement("a"), { href: URL.createObjectURL(new Blob([text], { type: "text/csv" })), download: name + ".csv" });
  link.click(); URL.revokeObjectURL(link.href);
}
$("#view").addEventListener("click", e => {
  const th = e.target.closest("th"); if (!th || th.textContent == "Actions") return;
  const t = th.closest("table"), [, ...body] = t.rows, i = th.cellIndex, dir = th.dataset.dir == "1" ? -1 : 1;
  if (body[0]?.cells.length < 2) return;
  th.dataset.dir = dir;
  body.sort((x, y) => dir * x.cells[i].textContent.localeCompare(y.cells[i].textContent, undefined, { numeric: true })).forEach(r => r.parentNode.append(r));
});
$("#modal").addEventListener("input", () => {
  const pid = $("#pid"); if (!pid) return;
  const p = db.products.find(x => x.product_id == pid.value.trim()), q = Number($("#modal [name=quantity]").value);
  if (p && q > 0) $("#info").innerHTML = info(p) + `<p><b>${q <= p.quantity ? "Left after sale: " + (p.quantity - q) : "⚠️ Not enough stock"}</b></p>`;
});
document.addEventListener("keydown", e => {
  if (e.key.toLowerCase() == "s" && !e.ctrlKey && !e.metaKey && !$("#modal").open && !e.target.matches("input,select")) { e.preventDefault(); $("header .sell").click(); }
});

load();
