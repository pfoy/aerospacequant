// Annual revenue and net income matched to SEC Company Facts, 2026-12-15.
// Retain the editorial path for future periods, then review the next filing.
import type data from '../data/defense_primes.json';
const verified: Record<string, (number|string|null)[]> = {
  "BA": [
    "2025-12-31",
    89463000000,
    2.23
  ],
  "RTX": [
    "2025-12-31",
    88603000000,
    6.73
  ],
  "LMT": [
    "2025-12-31",
    75048000000,
    5.02
  ],
  "GD": [
    "2025-12-31",
    52550000000,
    4.21
  ],
  "GE": [
    "2025-12-31",
    45855000000,
    8.7
  ],
  "NOC": [
    "2025-12-31",
    41954000000,
    4.18
  ],
  "LHX": [
    "2026-01-02",
    21865000000,
    1.61
  ],
  "HII": [
    "2025-12-31",
    12484000000,
    0.6
  ],
  "TDG": [
    "2026-09-30",
    10557000000,
    2.11
  ],
  "PLTR": [
    "2025-12-31",
    4475446000,
    1.63
  ],
  "KTOS": [
    "2025-12-28",
    1346800000,
    0.02
  ],
  "RKLB": [
    "2025-12-31",
    601799000,
    -0.2
  ]
};
export function reviewedCompany(c: typeof data.companies[number]) {
  const row=verified[c.ticker];
  return !!row && row[0]===c.fiscalYearEnd && row[1]===c.revenue && row[2]===c.netIncomeB && !!c.cik && !!c.name;
}
