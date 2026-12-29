// Màn hình chấm điểm: gửi dữ liệu tới API và hiển thị kết quả.
const COLUMN_TO_FIELD = {
  "customer code": "customer_code",
  "call failure": "call_failure",
  "complains": "complains",
  "subscription length": "subscription_length",
  "charge amount": "charge_amount",
  "seconds of use": "seconds_of_use",
  "frequency of use": "frequency_of_use",
  "frequency of sms": "frequency_of_sms",
  "distinct called numbers": "distinct_called_numbers",
  "age group": "age_group",
  "tariff plan": "tariff_plan",
  "status": "status",
};
const FIELDS = Object.values(COLUMN_TO_FIELD);
const PRIORITY_CLASS = { "Cao": "high", "Trung bình": "medium", "Theo dõi": "watch", "Thấp": "low" };
// Khách trung bình: mọi chỉ số lấy trung vị của tập train.
// Hai ví dụ chỉ khác nhau ở khiếu nại để dễ so sánh.
const TYPICAL_CUSTOMER = {
  call_failure: 6, subscription_length: 35, charge_amount: 0, seconds_of_use: 3068,
  frequency_of_use: 55, frequency_of_sms: 22, distinct_called_numbers: 21,
  age_group: 3, tariff_plan: 1, status: 1,
};
const EXAMPLES = {
  "example-no-complaint": { ...TYPICAL_CUSTOMER, customer_code: "KH001", complains: 0 },
  "example-complaint": { ...TYPICAL_CUSTOMER, customer_code: "KH002", complains: 1 },
};

const byId = (id) => document.getElementById(id);
// Không làm tròn thành 0% hay 100% tuyệt đối
const percent = (p) => p < 0.001 ? "<0,1%" : p > 0.999 ? ">99,9%" : (p * 100).toFixed(1).replace(".", ",") + "%";
let lastResults = [];

// Ô trống được bỏ qua để API báo thiếu; chữ được giữ nguyên để API báo sai kiểu.
function toValue(field, text) {
  const value = String(text).trim();
  if (value === "") return undefined;
  if (field === "customer_code" || Number.isNaN(Number(value))) return value;
  return Number(value);
}

async function requestScores(customers) {
  let response;
  try {
    response = await fetch("/api/churn-score", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ customers }),
    });
  } catch {
    throw new Error("Không kết nối được máy chủ. Kiểm tra uvicorn còn chạy rồi thử lại.");
  }
  if (response.status === 422) return { errors: (await response.json()).errors };
  if (response.status === 503) throw new Error((await response.json()).detail);
  if (!response.ok) throw new Error("Máy chủ gặp lỗi khi chấm điểm. Xem cửa sổ Terminal để biết chi tiết.");
  return response.json();
}

function drawTicks(rulerId, probabilities) {
  byId(rulerId).querySelector(".ticks").replaceChildren(...probabilities.map((p) => {
    const tick = document.createElement("i");
    tick.style.left = p * 100 + "%";
    return tick;
  }));
}

function fillList(id, messages) {
  byId(id).replaceChildren(...messages.map((text) => {
    const item = document.createElement("li");
    item.textContent = text;
    return item;
  }));
}

function addRow(tbody, cells) {
  const row = tbody.insertRow();
  for (const cell of cells) {
    const td = row.insertCell();
    if (cell instanceof Node) td.append(cell); else td.textContent = cell;
  }
  return row;
}

function makeTag(priority) {
  const tag = document.createElement("b");
  tag.className = "tag tag-" + PRIORITY_CLASS[priority];
  tag.textContent = priority;
  return tag;
}

// Chuyển giữa nhập form và tải CSV
document.querySelectorAll(".switch button").forEach((button) => {
  button.addEventListener("click", () => {
    document.querySelectorAll(".switch button").forEach((other) => {
      other.setAttribute("aria-pressed", String(other === button));
      byId(other.dataset.panel).hidden = other !== button;
    });
  });
});

// Nhập một khách hàng
const form = byId("customer-form");

function showFieldErrors(errors) {
  for (const field of FIELDS) {
    const error = errors.find((item) => item.field.split(".").pop() === field);
    byId(field + "-error").textContent = error ? error.message : "";
    byId(field).setAttribute("aria-invalid", String(Boolean(error)));
  }
}

function resetFormResult() {
  byId("form-result").hidden = true;
  byId("form-empty").hidden = false;
  byId("form-message").textContent = "";
}

form.addEventListener("input", resetFormResult);

for (const [buttonId, example] of Object.entries(EXAMPLES)) {
  byId(buttonId).addEventListener("click", () => {
    for (const [field, value] of Object.entries(example)) byId(field).value = value;
    showFieldErrors([]);
    resetFormResult();
  });
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  resetFormResult();
  const customer = {};
  for (const field of FIELDS) customer[field] = toValue(field, byId(field).value);
  const submit = form.querySelector("[type=submit]");
  submit.disabled = true;
  try {
    const data = await requestScores([customer]);
    showFieldErrors(data.errors || []);
    if (data.errors) {
      byId("form-message").textContent = `Có ${data.errors.length} ô cần sửa trước khi chấm điểm.`;
      form.querySelector("[aria-invalid=true]")?.focus();
      return;
    }
    const result = data.results[0];
    byId("result-title").replaceChildren(result.customer_code + " ", makeTag(result.priority));
    byId("result-score").textContent = percent(result.churn_probability);
    byId("result-advice").textContent = result.should_contact
      ? "Nên liên hệ hỗ trợ khách hàng này."
      : "Chưa cần liên hệ ở mức công suất đang dùng.";
    drawTicks("form-ruler", [result.churn_probability]);
    fillList("result-warnings", result.warnings);
    byId("form-empty").hidden = true;
    byId("form-result").hidden = false;
  } catch (error) {
    byId("form-message").textContent = error.message;
  } finally {
    submit.disabled = false;
  }
});

// Tải CSV
function parseCsv(text) {
  const source = text.replace(/^\uFEFF/, "");
  const firstLine = source.split(/\r?\n/, 1)[0];
  const separator = firstLine.split(";").length > firstLine.split(",").length ? ";" : ",";
  const rows = [];
  let row = [], cell = "", quoted = false, line = 1, startLine = 1;
  const endRow = () => {
    row.push(cell);
    if (row.some((value) => value.trim() !== "")) rows.push({ line: startLine, cells: row });
    row = []; cell = "";
  };
  for (let i = 0; i < source.length; i++) {
    const char = source[i];
    if (char === "\n") line++;
    if (quoted) {
      if (char === '"' && source[i + 1] === '"') { cell += '"'; i++; }
      else if (char === '"') quoted = false;
      else cell += char;
    } else if (char === '"') quoted = true;
    else if (char === separator) { row.push(cell); cell = ""; }
    else if (char === "\n") { endRow(); startLine = line; }
    else if (char !== "\r") cell += char;
  }
  endRow();
  return rows;
}

function readCustomers(text) {
  const rows = parseCsv(text);
  if (rows.length < 2) throw new Error("Tệp không có dòng dữ liệu nào. Tệp cần một dòng tên cột và ít nhất một khách hàng.");
  const headers = rows[0].cells.map((name) => name.trim());
  const fields = headers.map((name) => COLUMN_TO_FIELD[name.toLowerCase().replace(/[\s_]+/g, " ")]);
  const missing = FIELDS.filter((field) => field !== "customer_code" && !fields.includes(field));
  if (missing.length) {
    const names = Object.entries(COLUMN_TO_FIELD).filter(([, field]) => missing.includes(field)).map(([name]) => name);
    throw new Error("Tệp thiếu cột: " + names.join(", ") + ".");
  }

  const notes = [];
  const ignored = headers.filter((name, i) => !fields[i]);
  if (ignored.length) notes.push(`Không dùng và không gửi các cột: ${ignored.join(", ")}.`);
  const hasCode = fields.includes("customer_code");
  if (!hasCode) notes.push("Tệp không có cột customer_code, đã gán mã giả theo thứ tự dòng: KH1, KH2, ...");

  const customers = rows.slice(1).map(({ cells }, index) => {
    const customer = hasCode ? {} : { customer_code: "KH" + (index + 1) };
    fields.forEach((field, i) => { if (field) customer[field] = toValue(field, cells[i] ?? ""); });
    return customer;
  });
  return { customers, notes, lines: rows.slice(1).map((row) => row.line) };
}

async function scoreCsv(text) {
  byId("case-notes").hidden = true;
  byId("csv-result").hidden = true;
  byId("csv-errors").hidden = true;
  byId("csv-message").className = "";
  byId("csv-message").textContent = "Đang chấm điểm...";
  fillList("csv-notes", []);
  try {
    const { customers, notes, lines } = readCustomers(text);
    const data = await requestScores(customers);
    fillList("csv-notes", notes);
    if (data.errors) return showCsvErrors(data.errors, lines);
    showCsvResult(data.results);
  } catch (error) {
    byId("csv-message").className = "error";
    byId("csv-message").textContent = error.message;
  }
}

function showCsvErrors(errors, lines) {
  byId("csv-message").className = "error";
  byId("csv-message").textContent = `Chưa chấm điểm vì tệp có ${errors.length} lỗi. Sửa tệp rồi tải lại.`;
  const tbody = byId("csv-errors").querySelector("tbody");
  tbody.replaceChildren();
  for (const error of errors.slice(0, 50)) {
    const [, index, field] = error.field.split(".");
    addRow(tbody, [lines[index] ?? "Cả tệp", field ?? "", error.message]);
  }
  byId("csv-errors").hidden = false;
}

function showCsvResult(results) {
  lastResults = [...results].sort((a, b) => b.churn_probability - a.churn_probability);
  const contacts = lastResults.filter((item) => item.should_contact).length;
  byId("csv-message").textContent = "";
  byId("csv-summary").textContent = `Nên liên hệ ${contacts} trong ${lastResults.length} khách hàng`;
  drawTicks("csv-ruler", lastResults.map((item) => item.churn_probability));
  const tbody = byId("csv-result").querySelector("tbody");
  tbody.replaceChildren();
  for (const item of lastResults) {
    const row = addRow(tbody, [item.customer_code, percent(item.churn_probability), makeTag(item.priority),
      item.should_contact ? "Có" : "Không", item.warnings.join(" ")]);
    row.cells[1].className = "num";
  }
  byId("csv-result").hidden = false;
}

byId("csv-file").addEventListener("change", async (event) => {
  const [file] = event.target.files;
  if (file) await scoreCsv(await file.text());
  event.target.value = "";
});

// Ba nút dữ liệu mẫu: data-demo là tên tệp trên máy chủ
document.querySelectorAll("[data-demo]").forEach((button) => {
  button.addEventListener("click", async () => {
    try {
      const response = await fetch(`/demo/${button.dataset.demo}.csv`);
      if (!response.ok) throw new Error();
      await scoreCsv(await response.text());
      byId("case-notes").hidden = button.dataset.demo !== "cases";
    } catch {
      byId("csv-message").className = "error";
      byId("csv-message").textContent = "Không tải được dữ liệu mẫu. Kiểm tra uvicorn còn chạy rồi thử lại.";
    }
  });
});

byId("download-result").addEventListener("click", () => {
  const lines = ["customer_code,churn_probability,priority,should_contact"];
  for (const item of lastResults) {
    lines.push([item.customer_code, item.churn_probability, item.priority, item.should_contact ? "Có" : "Không"].join(","));
  }
  const link = document.createElement("a");
  link.href = URL.createObjectURL(new Blob(["\uFEFF" + lines.join("\n")], { type: "text/csv" }));
  link.download = "ket_qua_cham_diem.csv";
  link.click();
  URL.revokeObjectURL(link.href);
});
