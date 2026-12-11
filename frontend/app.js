const errorBox = document.querySelector("#error");
const balancesList = document.querySelector("#balances");
const transactionsList = document.querySelector("#transactions");
const form = document.querySelector("#new-transaction");

function showError(message) {
  errorBox.textContent = message;
  errorBox.hidden = false;
}

function clearError() {
  errorBox.textContent = "";
  errorBox.hidden = true;
}

// The API's `detail` is a text for 400 and 404, and a list of problems for 422.
function describeDetail(detail) {
  if (Array.isArray(detail)) {
    return detail
      .map((problem) => `${problem.loc.slice(1).join(".")}: ${problem.msg}`)
      .join("; ");
  }
  return String(detail);
}

async function callApi(path, options) {
  const response = await fetch(API_BASE + path, options);
  if (!response.ok) {
    let message = `The server answered ${response.status}`;
    try {
      const body = await response.json();
      message = describeDetail(body.detail);
    } catch {
      // The answer was not JSON: keep the generic message.
    }
    throw new Error(message);
  }
  return response.status === 204 ? null : response.json();
}

// Amounts stay strings all the way: they are never turned into numbers.
async function loadBalances() {
  const accounts = await callApi("/api/accounts");
  balancesList.replaceChildren();
  for (const account of accounts) {
    const item = document.createElement("li");
    item.textContent = `${account.name}: ${account.balance}`;
    balancesList.append(item);
  }
}

async function loadTransactions() {
  const transactions = await callApi("/api/transactions");
  transactionsList.replaceChildren();
  for (const t of transactions) {
    const item = document.createElement("li");
    const text = document.createElement("span");
    text.textContent = `${t.date} · ${t.account} · ${t.description} (${t.category}): ${t.amount}`;

    const button = document.createElement("button");
    button.type = "button";
    button.textContent = "Delete";
    button.addEventListener("click", () => deleteTransaction(t.id));

    item.append(text, button);
    transactionsList.append(item);
  }
}

async function refresh() {
  try {
    await Promise.all([loadBalances(), loadTransactions()]);
  } catch (error) {
    showError(error.message);
  }
}

async function deleteTransaction(id) {
  clearError();
  try {
    await callApi(`/api/transactions/${id}`, { method: "DELETE" });
    await refresh();
  } catch (error) {
    showError(error.message);
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  clearError();
  const data = new FormData(form);
  const transaction = {
    date: data.get("date"),
    account: data.get("account"),
    description: data.get("description"),
    category: data.get("category"),
    amount: data.get("amount"),
  };
  try {
    await callApi("/api/transactions", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(transaction),
    });
    form.reset();
    await refresh();
  } catch (error) {
    showError(error.message);
  }
});

refresh();
