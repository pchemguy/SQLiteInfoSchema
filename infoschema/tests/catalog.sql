CREATE TABLE widget(id INTEGER PRIMARY KEY AUTOINCREMENT, code TEXT UNIQUE);
CREATE TABLE sqliteXdemo(id INTEGER);
CREATE VIEW widget_view AS SELECT code FROM widget;
CREATE TEMP TABLE widget(temp_code);
CREATE TEMP VIEW widget_view AS SELECT temp_code FROM widget;
ATTACH ':memory:' AS aux;
CREATE TABLE aux.widget(aux_code);
CREATE VIEW aux.widget_view AS SELECT aux_code FROM widget;
CREATE INDEX main.idx_widget_code ON widget(code);
