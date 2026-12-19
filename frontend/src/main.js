const COMPANY_SIZES = ["1 человек", "2-10 человек", "11-50 человек", "51-200 человек", "Более 200 человек"];
const BUSINESS_SIZES = ["Старт", "Небольшой", "Средний", "Крупный", "Сеть"];
const TASK_VOLUMES = ["Точечная работа", "Один автомобиль", "Несколько автомобилей", "Парк", "Постоянное обслуживание"];
const NEED_VOLUMES = ["Разовая услуга", "Сезон", "Полгода", "Год", "Долгосрочно"];
const DEADLINES = ["Как можно скорее", "На этой неделе", "В этом месяце", "В квартале", "Срок гибкий"];

const form = document.getElementById("order-form");
const success = document.getElementById("success");
const submitButton = document.getElementById("submit");
const formError = document.getElementById("form-error");
const serviceSelect = document.getElementById("service_id");
const budgetInput = document.getElementById("budget");
const budgetValue = document.getElementById("budget-value");
const budgetHint = document.getElementById("budget-hint");

const fields = [
  "service_id",
  "budget",
  "first_name",
  "last_name",
  "middle_name",
  "phone",
  "email",
  "niche",
  "role",
  "task_type",
  "business_info",
  "contact_method",
  "convenient_time",
];

let services = [];
const startedAt = Date.now();
const clicks = [];
const hovers = [];

function visitCount() {
  const key = "lumen-visits";
  const next = Number(localStorage.getItem(key) || "0") + 1;
  localStorage.setItem(key, String(next));
  return next;
}

const visits = visitCount();

function money(value) {
  return new Intl.NumberFormat("ru-RU").format(value) + " ₽";
}

function parseRange(text) {
  const numbers = String(text || "")
    .replace(/\s/g, "")
    .match(/\d+/g);
  if (!numbers || numbers.length < 2) {
    return { min: 30000, max: 350000 };
  }
  let min = Number(numbers[0]);
  let max = Number(numbers[1]);
  if (min < 1000) min *= 1000;
  if (max < 1000) max *= 1000;
  if (min > max) [min, max] = [max, min];
  return { min, max };
}

function selectedService() {
  return services.find((item) => String(item.id) === serviceSelect.value) || null;
}

function syncBudget() {
  const service = selectedService();
  if (!service) {
    budgetHint.textContent = "Диапазон появится после выбора услуги.";
    budgetValue.textContent = money(Number(budgetInput.value));
    return;
  }
  const range = parseRange(service.budget_range);
  budgetInput.min = String(range.min);
  budgetInput.max = String(range.max);
  budgetInput.step = String(Math.max(1000, Math.round((range.max - range.min) / 20 / 1000) * 1000) || 1000);
  if (Number(budgetInput.value) < range.min || Number(budgetInput.value) > range.max) {
    budgetInput.value = String(Math.round((range.min + range.max) / 2));
  }
  budgetValue.textContent = money(Number(budgetInput.value));
  budgetHint.textContent = service.budget_range;
}

function syncScale(id, labels) {
  const input = document.getElementById(id);
  const output = document.getElementById(id + "-value");
  output.textContent = labels[Number(input.value) - 1];
}

function bindScale(id, labels) {
  const input = document.getElementById(id);
  syncScale(id, labels);
  input.addEventListener("input", () => syncScale(id, labels));
}

function textValue(id) {
  const node = document.getElementById(id);
  return node ? node.value.trim() : "";
}

function radioValue(name) {
  const node = form.querySelector(`input[name="${name}"]:checked`);
  return node ? node.value : "";
}

function blankToNull(value) {
  return value ? value : null;
}

function clearErrors() {
  formError.hidden = true;
  formError.textContent = "";
  form.querySelectorAll("[aria-invalid]").forEach((input) => input.removeAttribute("aria-invalid"));
  form.querySelectorAll(".has-error").forEach((holder) => holder.classList.remove("has-error"));
  fields.forEach((name) => {
    const node = document.getElementById(name + "-error");
    if (node) {
      node.hidden = true;
      node.textContent = "";
    }
  });
}

function showErrors(map) {
  const names = Object.keys(map || {});
  if (!names.length) {
    formError.hidden = false;
    formError.textContent = "Проверьте поля и отправьте заявку ещё раз.";
    return;
  }
  names.forEach((name) => {
    const node = document.getElementById(name + "-error");
    const input = document.getElementById(name) || form.querySelector(`[name="${name}"]`);
    if (!node) {
      formError.hidden = false;
      formError.textContent = map[name];
      return;
    }
    node.hidden = false;
    node.textContent = map[name];
    if (input) {
      input.setAttribute("aria-invalid", "true");
      const holder = input.closest(".field");
      if (holder) holder.classList.add("has-error");
    }
  });
  const first = form.querySelector("[aria-invalid='true']");
  if (first && first.focus) first.focus();
}

function payload() {
  const service = selectedService();
  return {
    first_name: textValue("first_name"),
    last_name: textValue("last_name"),
    middle_name: blankToNull(textValue("middle_name")),
    phone: blankToNull(textValue("phone")),
    email: blankToNull(textValue("email")),
    company: blankToNull(textValue("company")),
    business_info: textValue("business_info"),
    niche: textValue("niche"),
    company_size: COMPANY_SIZES[Number(document.getElementById("company_size").value) - 1],
    business_size: BUSINESS_SIZES[Number(document.getElementById("business_size").value) - 1],
    role: radioValue("role"),
    task_type: textValue("task_type"),
    task_volume: TASK_VOLUMES[Number(document.getElementById("task_volume").value) - 1],
    need_volume: NEED_VOLUMES[Number(document.getElementById("need_volume").value) - 1],
    deadline: DEADLINES[Number(document.getElementById("deadline").value) - 1],
    service_id: service ? service.id : null,
    product_interest: service ? service.services : "",
    budget: money(Number(budgetInput.value)),
    contact_method: radioValue("contact_method"),
    convenient_time: textValue("convenient_time"),
    comment: blankToNull(textValue("comment")),
    metrics: {
      time_on_page_sec: Math.round((Date.now() - startedAt) / 1000),
      visit_count: visits,
      clicks: clicks.slice(-40),
      hover_targets: hovers.slice(-40),
      extra: {
        language: navigator.language || "",
        timezone: Intl.DateTimeFormat().resolvedOptions().timeZone || "",
        page_url: window.location.href,
      },
    },
  };
}

function localProblems(data) {
  const problems = {};
  if (!data.service_id) problems.service_id = "Выберите услугу";
  if (data.last_name.length < 2) problems.last_name = "Укажите фамилию";
  if (data.first_name.length < 2) problems.first_name = "Укажите имя";
  if (!data.phone && !data.email) {
    problems.phone = "Укажите телефон или электронную почту";
    problems.email = "Укажите телефон или электронную почту";
  }
  if (data.niche.length < 2) problems.niche = "Укажите нишу бизнеса";
  if (!data.role) problems.role = "Выберите роль: сотрудник или руководитель";
  if (data.task_type.length < 2) problems.task_type = "Укажите тип задачи";
  if (data.business_info.length < 10) problems.business_info = "Опишите задачу хотя бы в нескольких словах";
  if (!data.contact_method) problems.contact_method = "Выберите способ связи";
  if (data.convenient_time.length < 2) problems.convenient_time = "Укажите удобное время связи";
  return problems;
}

async function loadServices() {
  try {
    const response = await fetch("/api/admin-settings", { headers: { Accept: "application/json" } });
    if (!response.ok) throw new Error("Не удалось загрузить услуги");
    services = await response.json();
    serviceSelect.replaceChildren();
    const placeholder = document.createElement("option");
    placeholder.value = "";
    placeholder.textContent = services.length ? "Выберите услугу" : "Услуги пока не добавлены";
    serviceSelect.appendChild(placeholder);
    services.forEach((item) => {
      const option = document.createElement("option");
      option.value = String(item.id);
      option.textContent = item.services;
      serviceSelect.appendChild(option);
    });
    syncBudget();
  } catch (error) {
    serviceSelect.replaceChildren();
    const option = document.createElement("option");
    option.value = "";
    option.textContent = "Не удалось загрузить услуги";
    serviceSelect.appendChild(option);
    formError.hidden = false;
    formError.textContent = "Список услуг сейчас недоступен. Обновите страницу.";
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  clearErrors();
  const data = payload();
  const problems = localProblems(data);
  if (Object.keys(problems).length) {
    showErrors(problems);
    return;
  }

  submitButton.disabled = true;
  try {
    const response = await fetch("/api/applications", {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "application/json" },
      body: JSON.stringify(data),
    });
    const body = await response.json().catch(() => ({}));
    if (response.ok) {
      form.hidden = true;
      success.hidden = false;
      document.getElementById("another").focus();
      return;
    }
    if (response.status === 429) {
      formError.hidden = false;
      formError.textContent = "Слишком много попыток. Подождите минуту.";
      return;
    }
    showErrors(body.fields || { form: body.detail || "Не удалось сохранить заявку" });
  } catch (error) {
    formError.hidden = false;
    formError.textContent = "Не удалось отправить заявку. Попробуйте ещё раз.";
  } finally {
    submitButton.disabled = false;
  }
});

document.getElementById("another").addEventListener("click", () => {
  form.reset();
  clearErrors();
  success.hidden = true;
  form.hidden = false;
  syncScale("company_size", COMPANY_SIZES);
  syncScale("business_size", BUSINESS_SIZES);
  syncScale("task_volume", TASK_VOLUMES);
  syncScale("need_volume", NEED_VOLUMES);
  syncScale("deadline", DEADLINES);
  syncBudget();
  document.getElementById("last_name").focus();
});

document.addEventListener("click", (event) => {
  const target = event.target.closest("button, input, select, textarea, label");
  if (!target) return;
  const name = target.id || target.name || target.tagName.toLowerCase();
  clicks.push(String(name).slice(0, 80));
});

document.addEventListener("pointerover", (event) => {
  const target = event.target.closest("button, input, select, textarea, a");
  if (!target) return;
  const name = target.id || target.name || target.tagName.toLowerCase();
  if (!hovers.includes(name)) hovers.push(String(name).slice(0, 80));
});

serviceSelect.addEventListener("change", syncBudget);
budgetInput.addEventListener("input", () => {
  budgetValue.textContent = money(Number(budgetInput.value));
});

bindScale("company_size", COMPANY_SIZES);
bindScale("business_size", BUSINESS_SIZES);
bindScale("task_volume", TASK_VOLUMES);
bindScale("need_volume", NEED_VOLUMES);
bindScale("deadline", DEADLINES);
syncBudget();
loadServices();
