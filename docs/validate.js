// The same rules as ibancheck/validate.py, answering with a reason key instead
// of a sentence so the page can say it in the visitor's language.
import { registry } from "./registry.js";

const DIGITS = "0123456789";
const LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ";
const ALNUM = DIGITS + LETTERS;

export function normalise(text) {
  return String(text ?? "")
    .replace(/[ \-.\u00a0]/g, "")
    .toUpperCase();
}

function toDigits(text) {
  return text.replace(/[A-Z]/g, (c) => String(c.charCodeAt(0) - 55));
}

export function remainder(text) {
  let value = 0;
  for (const character of toDigits(text)) value = (value * 10 + Number(character)) % 97;
  return value;
}

export function checksumOk(iban) {
  return remainder(iban.slice(4) + iban.slice(0, 4)) === 1;
}

export function checkDigits(country, bban) {
  return String(98 - remainder(bban + country + "00")).padStart(2, "0");
}

function runs(structure) {
  const out = [];
  let number = "";
  for (const character of structure) {
    if (/\d/.test(character)) number += character;
    else {
      out.push([character, Number(number)]);
      number = "";
    }
  }
  return out;
}

export function formatIban(iban) {
  let groups = registry.grouping[iban.slice(0, 2)];
  if (!groups) {
    groups = [];
    for (let i = 0; i < Math.floor(iban.length / 4); i += 1) groups.push(4);
    if (iban.length % 4) groups.push(iban.length % 4);
  }
  if (!groups.length) return iban;
  const out = [];
  let at = 0;
  for (const size of groups) {
    out.push(iban.slice(at, at + size));
    at += size;
  }
  if (at < iban.length) out.push(iban.slice(at));
  return out.filter(Boolean).join(" ");
}

function structureProblem(iban, structure) {
  let position = 5;
  let index = 4;
  for (const [kind, size] of runs(structure)) {
    for (let offset = 0; offset < size; offset += 1) {
      const character = iban[index + offset];
      if (kind === "n" && !DIGITS.includes(character)) return [position + offset, "digit", character];
      if (kind === "a" && !LETTERS.includes(character)) return [position + offset, "letter", character];
    }
    position += size;
    index += size;
  }
  return null;
}

function alternatives(iban) {
  const structure = registry.countries[iban.slice(0, 2)].structure;
  let found = 0;
  for (let index = 2; index < iban.length; index += 1) {
    for (const replacement of ALNUM) {
      if (replacement === iban[index]) continue;
      const candidate = iban.slice(0, index) + replacement + iban.slice(index + 1);
      if (structureProblem(candidate, structure)) continue;
      if (checksumOk(candidate)) found += 1;
    }
  }
  return found;
}

export function validate(text) {
  const iban = normalise(text);
  if (!iban) return { ok: false, kind: "invalid", iban, reasonKey: "empty" };

  const offending = [...iban].filter((c, i, all) => !ALNUM.includes(c) && all.indexOf(c) === i).join("");
  if (offending) return { ok: false, kind: "invalid", iban, reasonKey: "not_alnum", detail: offending };

  if (iban.length < 4) return { ok: false, kind: "invalid", iban, reasonKey: "too_short", actual: iban.length };

  const country = iban.slice(0, 2);
  if (![...country].every((c) => LETTERS.includes(c))) {
    return { ok: false, kind: "invalid", iban, reasonKey: "country_not_letters", detail: country };
  }

  const entry = registry.countries[country];
  if (!entry) return { ok: false, kind: "invalid", iban, country, reasonKey: "unknown_country", detail: country, total: Object.keys(registry.countries).length };

  if (!DIGITS.includes(iban[2]) || !DIGITS.includes(iban[3])) {
    return { ok: false, kind: "invalid", iban, country, countryName: entry.name, reasonKey: "check_not_digits", detail: iban.slice(2, 4) };
  }

  if (iban.length !== entry.length) {
    return { ok: false, kind: "invalid", iban, country, countryName: entry.name, reasonKey: "length", expected: entry.length, actual: iban.length };
  }

  const problem = structureProblem(iban, entry.structure);
  if (problem) {
    return { ok: false, kind: "invalid", iban, country, countryName: entry.name, reasonKey: "structure", position: problem[0], wanted: problem[1], found: problem[2] };
  }

  if (!checksumOk(iban)) {
    return {
      ok: false,
      kind: "invalid",
      iban,
      country,
      countryName: entry.name,
      reasonKey: "checksum",
      wanted: checkDigits(country, iban.slice(4)),
      alternatives: alternatives(iban),
    };
  }

  return { ok: true, kind: "iban", iban, country, countryName: entry.name, formatted: formatIban(iban) };
}
