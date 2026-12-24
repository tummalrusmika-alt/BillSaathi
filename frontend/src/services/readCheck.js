// Which values on the review screen do not add up?
// It only points at values. It never suggests a new one, so a real billing
// difference is not "corrected" away before the audit.

const TOLERANCE = 100; // Rs. 1.00 in paise, the same as rules C1 to C3

const number = (value) =>
  value === null || value === undefined || value === "" || !Number.isFinite(Number(value))
    ? null
    : Number(value);

const paise = (value) =>
  number(value) === null ? null : Math.round(number(value) * 100);

const differs = (a, b) => Math.abs(a - b) > TOLERANCE + 0.001;

export function readCheck(bill) {
  const items = {}; // item id -> true when its qty, rate and amount disagree
  const totals = new Set(); // names of the bill totals to look at
  const items_list = bill.items || [];

  for (const item of items_list) {
    const qty = number(item.qty);
    const rate = paise(item.unit_rate);
    const amount = paise(item.amount);

    if (qty !== null && rate !== null && amount !== null && differs(qty * rate, amount)) {
      items[item.id] = true;
    }
  }

  const subtotal = paise(bill.subtotal);
  const grand = paise(bill.grand_total);
  const balance = paise(bill.balance);
  const amounts = items_list.map((item) => paise(item.amount));

  if (subtotal !== null && amounts.every((value) => value !== null)) {
    if (differs(amounts.reduce((sum, value) => sum + value, 0), subtotal)) {
      totals.add("subtotal");
    }
  }

  if (subtotal !== null && grand !== null) {
    const expected = subtotal - (paise(bill.discount) ?? 0) + (paise(bill.tax) ?? 0);

    if (differs(expected, grand)) {
      ["subtotal", "discount", "tax", "grand_total"].forEach((name) => totals.add(name));
    }
  }

  if (grand !== null && balance !== null) {
    if (differs(grand - (paise(bill.advance) ?? 0), balance)) {
      ["grand_total", "advance", "balance"].forEach((name) => totals.add(name));
    }
  }

  return { items, totals, count: Object.keys(items).length + (totals.size ? 1 : 0) };
}
