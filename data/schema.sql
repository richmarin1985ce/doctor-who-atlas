PRAGMA foreign_keys=ON;
CREATE TABLE story(id TEXT PRIMARY KEY,title TEXT NOT NULL,medium TEXT,serial TEXT,release_date TEXT);
CREATE TABLE character(id TEXT PRIMARY KEY,name TEXT NOT NULL);
CREATE TABLE event(id TEXT PRIMARY KEY,story_id TEXT REFERENCES story(id),label TEXT NOT NULL,universe TEXT,era TEXT,year_min INTEGER,year_max INTEGER,confidence TEXT);
CREATE TABLE participation(event_id TEXT REFERENCES event(id),character_id TEXT REFERENCES character(id),personal_order REAL,incarnation TEXT,PRIMARY KEY(event_id,character_id));
CREATE TABLE precedence(before_id TEXT REFERENCES event(id),after_id TEXT REFERENCES event(id),character_id TEXT REFERENCES character(id),confidence TEXT);
CREATE TABLE arc(id TEXT PRIMARY KEY,title TEXT NOT NULL);
CREATE TABLE arc_story(arc_id TEXT REFERENCES arc(id),story_id TEXT REFERENCES story(id),reading_order REAL,PRIMARY KEY(arc_id,story_id));
CREATE TABLE evidence(id TEXT PRIMARY KEY,event_id TEXT REFERENCES event(id),url TEXT NOT NULL,revision TEXT,license TEXT,notes TEXT);
