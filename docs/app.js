import { registry } from "./registry.js";
import { validate } from "./validate.js";

const state = { lang: location.hash === "#en" ? "en" : "ar" };

// A two letter country code inside an Arabic sentence is wrapped so the bidi
// algorithm keeps it together; the full name gets its own line instead.
const iso = (text) => `\u2066${text}\u2069`;

const words = {
  ar: {
    title: "مدقق الآيبان",
    subtitle: "اكتب رقم آيبان وشوف هو صح ولا لأ، وإيه الغلط بالظبط، قبل ما الفلوس تتحرك.",
    langButton: "EN",
    tryHeading: "جرّب رقم",
    checksHeading: "اللي بيتفحص",
    notesHeading: "ليه الفحص بيقول السبب",
    rows: [
      ["الطول", "كل دولة ليها طول ثابت: مصر 29، إنجلترا 22، ألمانيا 22. الطول الغلط بيتمسك قبل أي حاجة."],
      ["الشكل", "بعد كود الدولة ورقم التحقق فيه حساب البنك، وكل دولة بتقول هو أرقام ولا حروف ولا الاتنين."],
      ["رقم التحقق", "أول رقمين بيتحسبوا من باقي الرقم بالقسمة على 97. رقم واحد غلط بيغيّر الباقي، فبيتمسك."],
      ["اللي مش بيتفحص", "الرقم صح مش معناه إن الحساب موجود: ده حساب حسابي على الرقم، مش استعلام على البنك."],
    ],
    notes: [
      ["الطول بيختلف من دولة لدولة.", "رقم إنجليزي 22 حرف، ومصري 29، وألمانيا 22. عشان كده الأداة بتقرأ كود الدولة الأول وبعدين تعرف الطول اللي تستناه."],
      ["رقم التحقق مش بيقول مكان الغلط.", "لو رقم واحد غلط، الأداة بتقول باقي الرقم بيقتضي إن رقم التحقق يبقى كذا، وبتحسب كام تغيير بحرف واحد كان هيعدّي كمان. مش بتقول أي واحد الصح، لأن ده تخمين في حساب حد."],
      ["الشكل بيتمسك قبل الحساب.", "حرف في مكان المفروض فيه رقم بيتقال في أنهي خانة، قبل ما رقم التحقق يتشاف خالص."],
      ["القائمة بمصدرها.", "87 دولة بأطوالها وشكلها في ملف واحد، مكتوب فيه المصدر وتاريخ القراءة، فتقدر تجادله بدل ما تثق فيه."],
    ],
    okHeadline: () => "رقم آيبان صحيح.",
    empty: "الخانة فاضية.",
    notAlnum: (chars) => `فيه حاجة مش حرف ولا رقم: ${chars}`,
    tooShort: (n) => `${n} حروف: الآيبان أربعة على الأقل، حرفين للدولة ورقمين للتحقق.`,
    countryNotLetters: (code) => `الآيبان بيبدأ بحرفين للدولة؛ ده بيبدأ بـ ${code}.`,
    unknownCountry: (code, total) => `${code} مش كود دولة في القائمة اللي مع الأداة (${total} دولة).`,
    checkNotDigits: (two) => `الحرفين اللي بعد كود الدولة هما رقم التحقق ولازم يكونوا أرقام؛ ده فيهم ${two}.`,
    length: (code, expected, actual) => `الآيبان في ${iso(code)} ${expected} حرف: كود الدولة، رقمين تحقق، وبعدين ${expected - 4}؛ ده فيه ${actual}.`,
    structure: (position, wanted, found, code) => `الخانة ${position} من رقم الحساب لازم تكون ${wanted}؛ الشكل في ${iso(code)} كده وده فيه ${found}.`,
    checksum: (wanted, alternatives) => alternatives
      ? `رقم التحقق مش مطابق لباقي الرقم: لو الباقي صح يبقى لازم يكون ${wanted}. فيه ${alternatives} تغيير تاني بحرف واحد كان هيعدّي كمان، فالأداة مش بتقول أي واحد الصح: قارن الرقم بالورقة.`
      : `رقم التحقق مش مطابق لباقي الرقم: لو الباقي صح يبقى لازم يكون ${wanted}. مفيش تغيير بحرف واحد بيعدّي، يعني فيه أكتر من حرف غلط.`,
    chips: ["GB · صحيح", "EG · صحيح", "GB · رقم غلط", "EG · ناقص رقم", "XX · مش دولة"],
    countryLine: "الدولة",
    lengthLine: "عدد الحروف",
    checkLine: "رقم التحقق",
    checkLineValue: "مظبوط",
  },
  en: {
    title: "IBAN checker",
    subtitle: "Type an IBAN and see whether it is right, exactly what is wrong, before the money moves.",
    langButton: "العربية",
    tryHeading: "Try a number",
    checksHeading: "What is checked",
    notesHeading: "Why the check gives a reason",
    rows: [
      ["Length", "Every country fixes its own: Egypt 29, Britain 22, Germany 22. A wrong length is caught before anything else."],
      ["Shape", "After the country code and the check digits comes the bank account, and each country says whether it is digits, letters or both."],
      ["Check digits", "The first two digits are arithmetic on the rest, divided by 97. One wrong character changes the remainder, so it is caught."],
      ["What it cannot do", "A number that passes is not an account that exists: this is arithmetic on the number, not a question to a bank."],
    ],
    notes: [
      ["The length belongs to the country.", "A British IBAN is 22 characters, an Egyptian one 29, a German one 22. The tool reads the country first, then knows the length to expect."],
      ["The check digits cannot say where the mistake is.", "When the check fails, the tool says what the check digits would be if the rest is right, and counts how many other single character changes would also pass. It never says which one is correct, because that would be a guess about somebody's account."],
      ["The shape is caught before the arithmetic.", "A letter where the country uses a digit is named at its position, before the check digits are looked at at all."],
      ["The list carries its source.", "87 countries, their lengths and their shapes, in one file with the source and the date it was read, so the list can be argued with instead of trusted."],
    ],
    okHeadline: (country) => `A valid IBAN in ${country}.`,
    empty: "The field is empty.",
    notAlnum: (chars) => `Something that is not a letter or a digit: ${chars}`,
    tooShort: (n) => `${n} characters: an IBAN is at least four, two letters for the country and two digits for the check.`,
    countryNotLetters: (code) => `An IBAN starts with two letters for the country; this starts with ${code}.`,
    unknownCountry: (code, total) => `${code} is not a country code in the registry this tool carries (${total} countries).`,
    checkNotDigits: (two) => `The two characters after the country code are the check digits and must be digits; this has ${two}.`,
    length: (name, expected, actual) => `An IBAN in ${name} is ${expected} characters: the country code, two check digits, then ${expected - 4}; this has ${actual}.`,
    structure: (position, wanted, found, name) => `Character ${position} of the account number should be a ${wanted}; ${name} uses that shape there and this has ${found}.`,
    checksum: (wanted, alternatives) => alternatives
      ? `The check digits do not match the rest of the number: if the rest is right they would be ${wanted}. ${alternatives} other single character changes would pass the check too, so it cannot say which character is wrong: compare it with the number on the paper.`
      : `The check digits do not match the rest of the number: if the rest is right they would be ${wanted}. No single character change makes it pass, so more than one character is wrong.`,
    chips: ["GB · valid", "EG · valid", "GB · one digit wrong", "EG · one digit short", "XX · not a country"],
    countryLine: "Country",
    lengthLine: "Characters",
    checkLine: "Check digits",
    checkLineValue: "match",
  },
};

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

const CHIP_VALUES = [
  "GB82 WEST 1234 5698 7654 32",
  "EG380019000500000000263180002",
  "GB82WEST12345698765433",
  "EG38001900050000000026318000",
  "XX0000000000000000",
];

function headline(t, result) {
  if (result.ok) return t.okHeadline(result.countryName);
  switch (result.reasonKey) {
    case "empty": return t.empty;
    case "not_alnum": return t.notAlnum(result.detail);
    case "too_short": return t.tooShort(result.actual);
    case "country_not_letters": return t.countryNotLetters(result.detail);
    case "unknown_country": return t.unknownCountry(result.detail, result.total);
    case "check_not_digits": return t.checkNotDigits(result.detail);
    case "length": return t.length(result.country, result.expected, result.actual);
    case "structure": return t.structure(result.position, result.wanted, result.found, result.country);
    default: return t.checksum(result.wanted, result.alternatives);
  }
}

function render() {
  const t = words[state.lang];
  document.documentElement.lang = state.lang;
  document.documentElement.dir = state.lang === "ar" ? "rtl" : "ltr";
  document.title = `${t.title} · ${state.lang === "ar" ? "IBAN checker" : "مدقق الآيبان"}`;
  document.getElementById("title").textContent = t.title;
  document.getElementById("subtitle").textContent = t.subtitle;
  document.getElementById("lang").textContent = t.langButton;
  document.getElementById("try-heading").textContent = t.tryHeading;
  document.getElementById("checks-heading").textContent = t.checksHeading;
  document.getElementById("notes-heading").textContent = t.notesHeading;

  const rows = document.getElementById("check-rows");
  rows.textContent = "";
  for (const [head, body] of t.rows) {
    const row = el("tr");
    row.append(el("td", "", head), el("td", "", body));
    rows.append(row);
  }

  const source = document.getElementById("source");
  source.textContent = `${registry.source.source}, read ${registry.source.read} · ${registry.source.summary_url} · ${registry.source.url}`;

  const notes = document.getElementById("notes");
  notes.textContent = "";
  for (const [head, body] of t.notes) {
    const item = el("li");
    item.append(el("b", "", head), document.createTextNode(` ${body}`));
    notes.append(item);
  }

  const chips = document.getElementById("chips");
  chips.textContent = "";
  CHIP_VALUES.forEach((value, index) => {
    const button = el("button", "", t.chips[index]);
    button.type = "button";
    button.addEventListener("click", () => {
      document.getElementById("iban").value = value;
      show(value);
    });
    chips.append(button);
  });

  show(document.getElementById("iban").value);
}

function show(text) {
  const t = words[state.lang];
  const result = validate(text);
  const box = document.getElementById("verdict");
  box.textContent = "";
  box.className = result.ok ? "" : "bad";
  if (!text.trim()) return;

  box.append(el("p", "headline", headline(t, result)));
  if (result.ok) {
    box.append(el("p", "line", `${t.countryLine}: ${result.country} (${result.countryName})`));
    const lengthLine = el("p", "line");
    lengthLine.append(document.createTextNode(`${t.lengthLine}: `), el("span", "num", String(result.iban.length)));
    box.append(lengthLine);
    const printed = el("p", "line");
    printed.append(document.createTextNode("IBAN: "), el("span", "num", result.formatted));
    box.append(printed);
  }
}

document.getElementById("lang").addEventListener("click", () => {
  state.lang = state.lang === "ar" ? "en" : "ar";
  history.replaceState(null, "", state.lang === "en" ? "#en" : "#");
  render();
  document.getElementById("lang").focus();
});

document.getElementById("iban").addEventListener("input", (event) => show(event.target.value));

const requested = new URLSearchParams(location.search).get("iban");
if (requested) document.getElementById("iban").value = requested;

render();
