// The page carries its own copy of the rules so it runs without the tool. These
// checks use the same numbers as the Python tests, so the two cannot drift apart
// without one of them going red.
import { validate, formatIban, checkDigits, checksumOk, normalise } from "../docs/validate.js";
import { registry } from "../docs/registry.js";
import fs from "fs";
import path from "path";
import { fileURLToPath } from "url";

const here = path.dirname(fileURLToPath(import.meta.url));
import assert from "assert";

let passed = 0;
function check(name, body) {
  try {
    body();
    passed += 1;
  } catch (error) {
    console.error(`FAIL ${name}`);
    console.error(`  ${error.message}`);
    process.exitCode = 1;
  }
}

check("published examples are accepted", () => {
  for (const [text, country] of [
    ["GB82 WEST 1234 5698 7654 32", "GB"],
    ["DE89 3704 0044 0532 0130 00", "DE"],
    ["NL91ABNA0417164300", "NL"],
    ["EG380019000500000000263180002", "EG"],
  ]) {
    const result = validate(text);
    assert.ok(result.ok, `${text}: ${result.reasonKey}`);
    assert.equal(result.country, country);
  }
});

check("spaces, dashes and lower case are the same number", () => {
  assert.equal(normalise("gb82-west 1234.5698 7654 32"), "GB82WEST12345698765432");
});

check("Egypt is printed without spaces, Britain in fours", () => {
  assert.equal(formatIban("EG380019000500000000263180002"), "EG380019000500000000263180002");
  assert.equal(formatIban("GB82WEST12345698765432"), "GB82 WEST 1234 5698 7654 32");
});

check("the check digits are arithmetic on the rest", () => {
  assert.equal(checkDigits("DE", "370400440532013000"), "89");
  assert.ok(checksumOk("GB82WEST12345698765432"));
});

check("an empty field says so", () => {
  assert.equal(validate("").reasonKey, "empty");
});

check("a country that is not in the registry is named", () => {
  const result = validate("XX0000000000000000");
  assert.equal(result.reasonKey, "unknown_country");
  assert.equal(result.detail, "XX");
});

check("a number of the wrong length says how long the country needs", () => {
  const result = validate("EG38001900050000000026318000");
  assert.equal(result.reasonKey, "length");
  assert.equal(result.expected, 29);
  assert.equal(result.actual, 28);
});

check("a letter where the country uses digits is refused at its position", () => {
  const result = validate("DE8937040044053201300A");
  assert.equal(result.reasonKey, "structure");
  assert.equal(result.position, 22);
  assert.equal(result.wanted, "digit");
});

check("one wrong character is caught and the check digits are named", () => {
  const result = validate("GB82WEST12345698765433");
  assert.equal(result.reasonKey, "checksum");
  assert.equal(result.wanted, "55");
  assert.ok(result.alternatives > 1);
});

check("two swapped characters are caught", () => {
  assert.equal(validate("GB82WEST12345698765423").reasonKey, "checksum");
});

check("something that is not a letter or a digit is named", () => {
  assert.equal(validate("GB82WEST1234569876543$").reasonKey, "not_alnum");
});

check("the page's registry matches the tool's", () => {
  const python = fs.readFileSync(path.join(here, "..", "ibancheck", "registry.py"), "utf8");
  for (const [code, entry] of Object.entries(registry.countries)) {
    assert.ok(python.includes(`"${code}": ("${entry.name}", ${entry.length}, "${entry.structure}")`), `${code} differs from registry.py`);
  }
  const count = (python.match(/^    "[A-Z]{2}": \("/gm) || []).length;
  assert.equal(Object.keys(registry.countries).length, count, "the page has a different number of countries");
});

check("every country in the page's registry adds up", () => {
  for (const [code, entry] of Object.entries(registry.countries)) {
    const total = entry.structure.match(/\d+[nac]/g).reduce((sum, run) => sum + Number(run.slice(0, -1)), 0);
    assert.equal(total, entry.length - 4, `${code}: runs do not add up to the length less four`);
  }
});

console.log(`browser engine: ${passed} checks passed`);
