PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS sprint (
 id INTEGER PRIMARY KEY, title TEXT NOT NULL, start_date TEXT NOT NULL, end_date TEXT NOT NULL,
 state TEXT NOT NULL DEFAULT 'active' CHECK(state IN ('active','closed')),
 CHECK(start_date <= end_date)
);
CREATE UNIQUE INDEX IF NOT EXISTS one_active ON sprint(state) WHERE state='active';
CREATE TABLE IF NOT EXISTS task (
 id INTEGER PRIMARY KEY, title TEXT NOT NULL, description TEXT NOT NULL DEFAULT '',
 priority TEXT NOT NULL CHECK(priority IN ('low','normal','high')), due_date TEXT,
 estimate INTEGER NOT NULL CHECK(estimate BETWEEN 1 AND 4800),
 status TEXT NOT NULL CHECK(status IN ('backlog','todo','doing','done')),
 sprint_id INTEGER REFERENCES sprint(id), created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 completed_at TEXT,
 CHECK((status='backlog' AND sprint_id IS NULL) OR (status<>'backlog' AND sprint_id IS NOT NULL))
);
CREATE TABLE IF NOT EXISTS review (
 id INTEGER PRIMARY KEY, sprint_id INTEGER NOT NULL UNIQUE REFERENCES sprint(id),
 note TEXT NOT NULL, total INTEGER NOT NULL, done INTEGER NOT NULL,
 closed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, CHECK(done BETWEEN 0 AND total)
);
