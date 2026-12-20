import json
import re
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Set, Tuple


BASE_DIR = Path(__file__).resolve().parent
CUSTOM_DICT_PATH = BASE_DIR / "custom_words.json"

WORD_RE = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")

# Compact starter English frequency table (extendable via custom_words.json)
STARTER_FREQUENCIES: Dict[str, int] = {
    "the": 100000, "of": 75000, "and": 70000, "to": 68000, "a": 65000,
    "in": 60000, "is": 55000, "it": 50000, "you": 48000, "that": 46000,
    "he": 42000, "was": 40000, "for": 39000, "on": 38000, "are": 37000,
    "as": 35000, "with": 34000, "his": 32000, "they": 31000, "at": 30000,
    "be": 29000, "this": 28000, "have": 27500, "from": 27000, "or": 25000,
    "one": 24000, "had": 23000, "by": 22500, "word": 22000, "but": 21500,
    "not": 21000, "what": 20500, "all": 20000, "were": 19500, "we": 19000,
    "when": 18500, "your": 18000, "can": 17500, "said": 17000, "there": 16500,
    "use": 16000, "an": 15800, "each": 15500, "which": 15000, "she": 14800,
    "do": 14500, "how": 14200, "their": 14000, "if": 13800, "will": 13500,
    "up": 13000, "other": 12800, "about": 12500, "out": 12200, "many": 12000,
    "then": 11800, "them": 11500, "these": 11200, "so": 11000, "some": 10800,
    "her": 10500, "would": 10200, "make": 10000, "like": 9800, "him": 9600,
    "into": 9400, "time": 9200, "has": 9000, "look": 8800, "two": 8600,
    "more": 8400, "write": 8200, "go": 8000, "see": 7900, "number": 7800,
    "no": 7700, "way": 7600, "could": 7500, "people": 7400, "my": 7300,
    "than": 7200, "first": 7100, "water": 7000, "been": 6900, "call": 6800,
    "who": 6700, "oil": 6600, "its": 6500, "now": 6400, "find": 6300,
    "long": 6200, "down": 6100, "day": 6000, "did": 5900, "get": 5800,
    "come": 5700, "made": 5600, "may": 5500, "part": 5400, "over": 5300,
    "new": 5200, "sound": 5100, "take": 5000, "only": 4900, "little": 4800,
    "work": 4700, "know": 4600, "place": 4500, "year": 4400, "live": 4300,
    "me": 4200, "back": 4100, "give": 4000, "most": 3950, "very": 3900,
    "after": 3850, "thing": 3800, "our": 3750, "just": 3700, "name": 3650,
    "good": 3600, "sentence": 3550, "man": 3500, "think": 3450, "say": 3400,
    "great": 3350, "where": 3300, "help": 3250, "through": 3200, "much": 3150,
    "before": 3100, "line": 3050, "right": 3000, "too": 2950, "mean": 2900,
    "old": 2850, "any": 2800, "same": 2750, "tell": 2700, "boy": 2650,
    "follow": 2600, "came": 2550, "want": 2500, "show": 2450, "also": 2400,
    "around": 2350, "form": 2300, "three": 2250, "small": 2200, "set": 2150,
    "put": 2100, "end": 2050, "does": 2000, "another": 1950, "well": 1900,
    "large": 1850, "must": 1800, "big": 1750, "even": 1700, "such": 1650,
    "because": 1600, "turn": 1550, "here": 1500, "why": 1450, "ask": 1400,
    "went": 1350, "men": 1300, "read": 1250, "need": 1200, "land": 1150,
    "different": 1100, "home": 1050, "us": 1000, "move": 980, "try": 960,
    "kind": 940, "hand": 920, "picture": 900, "again": 880, "change": 860,
    "off": 840, "play": 820, "spell": 800, "air": 780, "away": 760,
    "animal": 740, "house": 720, "point": 700, "page": 680, "letter": 660,
    "mother": 640, "answer": 620, "found": 600, "study": 590, "still": 580,
    "learn": 570, "should": 560, "america": 550, "world": 540, "high": 530,
    "every": 520, "near": 510, "add": 500, "food": 490, "between": 480,
    "own": 470, "below": 460, "country": 450, "plant": 440, "last": 430,
    "school": 420, "father": 410, "keep": 400, "tree": 395, "never": 390,
    "start": 385, "city": 380, "earth": 375, "eye": 370, "light": 365,
    "thought": 360, "head": 355, "under": 350, "story": 345, "saw": 340,
    "left": 335, "don't": 330, "few": 325, "while": 320, "along": 315,
    "might": 310, "close": 305, "something": 300, "seem": 295, "next": 290,
    "hard": 285, "open": 280, "example": 275, "begin": 270, "life": 265,
    "always": 260, "those": 255, "both": 250, "paper": 245, "together": 240,
    "got": 235, "group": 230, "often": 225, "run": 220, "important": 215,
    "until": 210, "children": 205, "side": 200, "feet": 195, "car": 190,
    "mile": 185, "night": 180, "walk": 175, "white": 170, "sea": 165,
    "began": 160, "grow": 155, "took": 150, "river": 145, "four": 140,
    "carry": 135, "state": 130, "once": 125, "book": 120, "hear": 115,
    "stop": 110, "without": 105, "second": 100, "late": 98, "miss": 96,
    "idea": 94, "enough": 92, "eat": 90, "face": 88, "watch": 86,
    "far": 84, "indian": 82, "real": 80, "almost": 78, "let": 76,
    "above": 74, "girl": 72, "sometimes": 70, "mountain": 68, "cut": 66,
    "young": 64, "talk": 62, "soon": 60, "list": 58, "song": 56,
    "being": 54, "leave": 52, "family": 50, "it's": 48, "check": 46,
    "checker": 44, "suggestion": 42, "suggestions": 40, "distance": 38,
    "dictionary": 36, "accuracy": 34, "mistake": 32, "mistakes": 30,
    "replace": 28, "replacement": 26, "highlight": 24, "realtime": 20,
}


def levenshtein_distance(a: str, b: str) -> int:
    """Compute Levenshtein edit distance with O(min(m, n)) space."""
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    if len(a) < len(b):
        a, b = b, a

    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, start=1):
        curr = [i]
        for j, cb in enumerate(b, start=1):
            cost = 0 if ca == cb else 1
            curr.append(min(curr[-1] + 1, prev[j] + 1, prev[j - 1] + cost))
        prev = curr
    return prev[-1]


@dataclass
class Misspelling:
    word: str
    start: int
    end: int
    suggestions: List[Tuple[str, int, float]]  # (candidate, distance, score)


@dataclass
class SpellChecker:
    custom_path: Path = field(default_factory=lambda: CUSTOM_DICT_PATH)
    frequencies: Counter = field(default_factory=Counter)
    custom_words: Set[str] = field(default_factory=set)

    def __post_init__(self) -> None:
        self.custom_path = Path(self.custom_path)
        self.frequencies = Counter(STARTER_FREQUENCIES)
        self.load_custom_dictionary()

    def load_custom_dictionary(self) -> None:
        if not self.custom_path.exists():
            self.custom_words = set()
            return
        data = json.loads(self.custom_path.read_text(encoding="utf-8"))
        words = data.get("words", []) if isinstance(data, dict) else data
        self.custom_words = {str(w).strip().lower() for w in words if str(w).strip()}
        for w in self.custom_words:
            self.frequencies[w] = max(self.frequencies[w], 25)

    def save_custom_dictionary(self) -> None:
        self.custom_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {"words": sorted(self.custom_words)}
        tmp = self.custom_path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        tmp.replace(self.custom_path)

    def learn_text(self, text: str) -> None:
        for match in WORD_RE.finditer(text):
            token = match.group(0).lower()
            self.frequencies[token] += 1

    def add_word(self, word: str) -> None:
        clean = word.strip().lower()
        if not clean:
            return
        self.custom_words.add(clean)
        self.frequencies[clean] = max(self.frequencies[clean], 50)
        self.save_custom_dictionary()

    def is_known(self, word: str) -> bool:
        low = word.lower()
        if low in self.frequencies or low in self.custom_words:
            return True
        if low.endswith("'s") and low[:-2] in self.frequencies:
            return True
        return False

    def _edits1(self, word: str) -> Set[str]:
        letters = "abcdefghijklmnopqrstuvwxyz'"
        splits = [(word[:i], word[i:]) for i in range(len(word) + 1)]
        deletes = [L + R[1:] for L, R in splits if R]
        transposes = [L + R[1] + R[0] + R[2:] for L, R in splits if len(R) > 1]
        replaces = [L + c + R[1:] for L, R in splits if R for c in letters]
        inserts = [L + c + R for L, R in splits for c in letters]
        return set(deletes + transposes + replaces + inserts)

    def suggest(self, word: str, max_distance: int = 2, limit: int = 5) -> List[Tuple[str, int, float]]:
        low = word.lower()
        if self.is_known(low):
            return [(low, 0, 1.0)]

        pool: Set[str] = set()
        ed1 = self._edits1(low)
        for cand in ed1:
            if cand in self.frequencies or cand in self.custom_words:
                pool.add(cand)

        if not pool and max_distance >= 2:
            for cand in ed1:
                for cand2 in self._edits1(cand):
                    if cand2 in self.frequencies or cand2 in self.custom_words:
                        pool.add(cand2)
                        if len(pool) >= 120:
                            break
                if len(pool) >= 120:
                    break

        if not pool:
            # Fallback scan over dictionary filtered by length proximity
            for vocab_word in self.frequencies:
                if abs(len(vocab_word) - len(low)) <= max_distance:
                    if levenshtein_distance(low, vocab_word) <= max_distance:
                        pool.add(vocab_word)

        ranked: List[Tuple[str, int, float]] = []
        max_freq = max(self.frequencies.values()) if self.frequencies else 1
        for cand in pool:
            dist = levenshtein_distance(low, cand)
            if dist > max_distance:
                continue
            freq_norm = (self.frequencies[cand] / max_freq) ** 0.25
            first_letter_bonus = 0.15 if (cand and low and cand[0] == low[0]) else 0.0
            score = (1.0 / (1.0 + dist)) + 0.35 * freq_norm + first_letter_bonus
            ranked.append((cand, dist, round(score, 4)))

        ranked.sort(key=lambda item: (-item[2], item[1], item[0]))
        return ranked[:limit]

    def check_text(self, text: str, limit: int = 5) -> List[Misspelling]:
        issues: List[Misspelling] = []
        for match in WORD_RE.finditer(text):
            token = match.group(0)
            if not self.is_known(token):
                suggestions = self.suggest(token, limit=limit)
                issues.append(
                    Misspelling(
                        word=token,
                        start=match.start(),
                        end=match.end(),
                        suggestions=suggestions,
                    )
                )
        return issues


def format_cli_report(text: str, issues: Iterable[Misspelling]) -> str:
    issue_list = list(issues)
    lines: List[str] = []
    if not issue_list:
        return "No spelling mistakes detected."

    # Inline bracketed preview
    parts: List[str] = []
    cursor = 0
    for item in issue_list:
        parts.append(text[cursor:item.start])
        top = item.suggestions[0][0] if item.suggestions else "?"
        parts.append(f"[{item.word} -> {top}]")
        cursor = item.end
    parts.append(text[cursor:])
    lines.append("Highlighted Text:")
    lines.append("".join(parts))
    lines.append("\nDetected Issues:")
    for idx, item in enumerate(issue_list, start=1):
        sug_str = ", ".join(f"{w} (d={d})" for w, d, _ in item.suggestions) or "no suggestions"
        lines.append(f"  {idx}. '{item.word}' @ [{item.start}:{item.end}] -> {sug_str}")
    return "\n".join(lines)


def run_cli() -> None:
    checker = SpellChecker()
    print("=== Spell Checker App ===")
    print("Paste/type your text, then press Enter (or type 'quit' to exit).")
    while True:
        text = input("\nText> ").strip()
        if not text:
            continue
        if text.lower() == "quit":
            break
        issues = checker.check_text(text)
        print(format_cli_report(text, issues))


def run_gui() -> None:
    import tkinter as tk
    from tkinter import messagebox, ttk

    checker = SpellChecker()
    root = tk.Tk()
    root.title("Spell Checker App")
    root.geometry("960x600")

    top = ttk.Frame(root, padding=10)
    top.pack(fill="both", expand=True)

    editor_frame = ttk.LabelFrame(top, text="Text Passage (Real-Time Highlighting)", padding=6)
    editor_frame.pack(side="left", fill="both", expand=True)

    text_widget = tk.Text(editor_frame, wrap="word", font=("Segoe UI", 11), undo=True)
    text_widget.pack(fill="both", expand=True)
    text_widget.tag_configure("misspelled", underline=True, foreground="#b91c1c", background="#fee2e2")
    text_widget.insert("1.0", "Ths aplication detects speling mistaks and sugests replacment words.")

    side = ttk.Frame(top, padding=(10, 0, 0, 0), width=310)
    side.pack(side="right", fill="y")
    side.pack_propagate(False)

    status_var = tk.StringVar(value="Issues: 0")
    ttk.Label(side, textvariable=status_var, font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 6))

    ttk.Label(side, text="Detected Words:").pack(anchor="w")
    issue_list = tk.Listbox(side, height=9)
    issue_list.pack(fill="x", pady=(2, 8))

    ttk.Label(side, text="Ranked Suggestions:").pack(anchor="w")
    sug_list = tk.Listbox(side, height=8)
    sug_list.pack(fill="x", pady=(2, 8))

    current_issues: List[Misspelling] = []

    def index_to_tk(offset: int) -> str:
        return f"1.0+{offset}c"

    def highlight_now(*_event: object) -> None:
        nonlocal current_issues
        content = text_widget.get("1.0", "end-1c")
        text_widget.tag_remove("misspelled", "1.0", "end")
        current_issues = checker.check_text(content)

        for item in current_issues:
            text_widget.tag_add("misspelled", index_to_tk(item.start), index_to_tk(item.end))

        issue_list.delete(0, "end")
        for item in current_issues:
            issue_list.insert("end", f"{item.word} ({item.start})")
        status_var.set(f"Issues: {len(current_issues)}")

    def on_issue_select(*_event: object) -> None:
        sel = issue_list.curselection()
        sug_list.delete(0, "end")
        if not sel:
            return
        item = current_issues[sel[0]]
        for cand, dist, score in item.suggestions:
            sug_list.insert("end", f"{cand}  (d={dist}, s={score})")
        text_widget.tag_remove("sel", "1.0", "end")
        text_widget.tag_add("sel", index_to_tk(item.start), index_to_tk(item.end))
        text_widget.see(index_to_tk(item.start))

    def apply_suggestion(*_event: object) -> None:
        isel = issue_list.curselection()
        ssel = sug_list.curselection()
        if not isel or not ssel:
            return
        item = current_issues[isel[0]]
        replacement = item.suggestions[ssel[0]][0]
        start_idx = index_to_tk(item.start)
        end_idx = index_to_tk(item.end)
        text_widget.delete(start_idx, end_idx)
        text_widget.insert(start_idx, replacement)
        highlight_now()

    def add_selected_to_dict() -> None:
        sel = issue_list.curselection()
        if not sel:
            messagebox.showinfo("Select Word", "Select a misspelled word first.")
            return
        word = current_issues[sel[0]].word
        checker.add_word(word)
        highlight_now()

    btns = ttk.Frame(side)
    btns.pack(fill="x", pady=(4, 0))
    ttk.Button(btns, text="Replace", command=apply_suggestion).pack(side="left", padx=(0, 4))
    ttk.Button(btns, text="Add to Dict", command=add_selected_to_dict).pack(side="left")
    ttk.Button(btns, text="Check", command=highlight_now).pack(side="right")

    text_widget.bind("<KeyRelease>", highlight_now)
    issue_list.bind("<<ListboxSelect>>", on_issue_select)
    sug_list.bind("<Double-1>", apply_suggestion)

    highlight_now()
    root.mainloop()


if __name__ == "__main__":
    if "--gui" in sys.argv:
        run_gui()
    else:
        run_cli()