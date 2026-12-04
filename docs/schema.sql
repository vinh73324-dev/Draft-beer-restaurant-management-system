-- Schema triển khai MySQL; dùng Alembic để tạo DB mới. Không chạy chồng vào DB nhóm.


CREATE TABLE areas (
	id INTEGER NOT NULL AUTO_INCREMENT,
	name VARCHAR(100) NOT NULL,
	PRIMARY KEY (id)
)ENGINE=InnoDB CHARSET=utf8mb4

;


CREATE TABLE menu_categories (
	id INTEGER NOT NULL AUTO_INCREMENT,
	name VARCHAR(100) NOT NULL,
	PRIMARY KEY (id)
)ENGINE=InnoDB CHARSET=utf8mb4

;


CREATE TABLE mutation_lock (
	id INTEGER NOT NULL AUTO_INCREMENT,
	PRIMARY KEY (id)
)ENGINE=InnoDB CHARSET=utf8mb4

;


CREATE TABLE users (
	id INTEGER NOT NULL AUTO_INCREMENT,
	username VARCHAR(80) NOT NULL,
	name VARCHAR(120) NOT NULL,
	password_hash VARCHAR(256) NOT NULL,
	role_code VARCHAR(20) NOT NULL,
	is_active BOOL NOT NULL,
	PRIMARY KEY (id),
	UNIQUE (username)
)ENGINE=InnoDB CHARSET=utf8mb4

;


CREATE TABLE area_assignments (
	user_id INTEGER NOT NULL,
	area_id INTEGER NOT NULL,
	PRIMARY KEY (user_id, area_id),
	FOREIGN KEY(user_id) REFERENCES users (id),
	FOREIGN KEY(area_id) REFERENCES areas (id)
)ENGINE=InnoDB CHARSET=utf8mb4

;


CREATE TABLE auth_tokens (
	digest VARCHAR(64) NOT NULL,
	user_id INTEGER NOT NULL,
	expires_at DATETIME NOT NULL,
	PRIMARY KEY (digest),
	FOREIGN KEY(user_id) REFERENCES users (id)
)ENGINE=InnoDB CHARSET=utf8mb4

;


CREATE TABLE dining_tables (
	id INTEGER NOT NULL AUTO_INCREMENT,
	code VARCHAR(20) NOT NULL,
	area_id INTEGER NOT NULL,
	capacity INTEGER NOT NULL,
	status VARCHAR(24) NOT NULL,
	version INTEGER NOT NULL,
	PRIMARY KEY (id),
	CHECK (capacity > 0),
	UNIQUE (code),
	FOREIGN KEY(area_id) REFERENCES areas (id)
)ENGINE=InnoDB CHARSET=utf8mb4

;

CREATE INDEX ix_dining_tables_area_id ON dining_tables (area_id);


CREATE TABLE idempotency_keys (
	id INTEGER NOT NULL AUTO_INCREMENT,
	actor_id INTEGER NOT NULL,
	request_key VARCHAR(100) NOT NULL,
	fingerprint VARCHAR(64) NOT NULL,
	result TEXT NOT NULL,
	PRIMARY KEY (id),
	UNIQUE (actor_id, request_key),
	FOREIGN KEY(actor_id) REFERENCES users (id)
)ENGINE=InnoDB CHARSET=utf8mb4

;


CREATE TABLE menu_items (
	id INTEGER NOT NULL AUTO_INCREMENT,
	category_id INTEGER NOT NULL,
	name VARCHAR(120) NOT NULL,
	unit VARCHAR(20) NOT NULL,
	price NUMERIC(12, 0) NOT NULL,
	station VARCHAR(20) NOT NULL,
	available BOOL NOT NULL,
	PRIMARY KEY (id),
	CHECK (price >= 0),
	FOREIGN KEY(category_id) REFERENCES menu_categories (id)
)ENGINE=InnoDB CHARSET=utf8mb4

;


CREATE TABLE shifts (
	id INTEGER NOT NULL AUTO_INCREMENT,
	user_id INTEGER NOT NULL,
	area_id INTEGER NOT NULL,
	received_at DATETIME NOT NULL,
	handed_at DATETIME,
	PRIMARY KEY (id),
	FOREIGN KEY(user_id) REFERENCES users (id),
	FOREIGN KEY(area_id) REFERENCES areas (id)
)ENGINE=InnoDB CHARSET=utf8mb4

;


CREATE TABLE table_sessions (
	id INTEGER NOT NULL AUTO_INCREMENT,
	assigned_to INTEGER NOT NULL,
	opened_by INTEGER NOT NULL,
	opened_at DATETIME NOT NULL,
	closed_at DATETIME,
	status VARCHAR(20) NOT NULL,
	guest_count INTEGER NOT NULL,
	note TEXT NOT NULL,
	merged_into INTEGER,
	version INTEGER NOT NULL,
	bill_revision INTEGER NOT NULL,
	PRIMARY KEY (id),
	CHECK (guest_count > 0),
	FOREIGN KEY(assigned_to) REFERENCES users (id),
	FOREIGN KEY(opened_by) REFERENCES users (id),
	FOREIGN KEY(merged_into) REFERENCES table_sessions (id)
)ENGINE=InnoDB CHARSET=utf8mb4

;


CREATE TABLE action_logs (
	id INTEGER NOT NULL AUTO_INCREMENT,
	actor_id INTEGER NOT NULL,
	session_id INTEGER,
	action VARCHAR(40) NOT NULL,
	detail TEXT NOT NULL,
	created_at DATETIME NOT NULL,
	PRIMARY KEY (id),
	FOREIGN KEY(actor_id) REFERENCES users (id),
	FOREIGN KEY(session_id) REFERENCES table_sessions (id)
)ENGINE=InnoDB CHARSET=utf8mb4

;


CREATE TABLE active_occupancy (
	table_id INTEGER NOT NULL,
	session_id INTEGER NOT NULL,
	PRIMARY KEY (table_id),
	FOREIGN KEY(table_id) REFERENCES dining_tables (id),
	FOREIGN KEY(session_id) REFERENCES table_sessions (id)
)ENGINE=InnoDB CHARSET=utf8mb4

;

CREATE INDEX ix_active_occupancy_session_id ON active_occupancy (session_id);


CREATE TABLE customer_orders (
	id INTEGER NOT NULL AUTO_INCREMENT,
	session_id INTEGER NOT NULL,
	origin_session_id INTEGER NOT NULL,
	created_by INTEGER NOT NULL,
	created_at DATETIME NOT NULL,
	sent_at DATETIME,
	PRIMARY KEY (id),
	FOREIGN KEY(session_id) REFERENCES table_sessions (id),
	FOREIGN KEY(origin_session_id) REFERENCES table_sessions (id),
	FOREIGN KEY(created_by) REFERENCES users (id)
)ENGINE=InnoDB CHARSET=utf8mb4

;

CREATE INDEX ix_customer_orders_session_id ON customer_orders (session_id);


CREATE TABLE payment_requests (
	id INTEGER NOT NULL AUTO_INCREMENT,
	session_id INTEGER NOT NULL,
	requested_by INTEGER NOT NULL,
	reviewed_by INTEGER,
	amount NUMERIC(12, 0) NOT NULL,
	bill_revision INTEGER NOT NULL,
	status VARCHAR(20) NOT NULL,
	reason VARCHAR(500) NOT NULL,
	method VARCHAR(30) NOT NULL,
	reference VARCHAR(100) NOT NULL,
	created_at DATETIME NOT NULL,
	reviewed_at DATETIME,
	PRIMARY KEY (id),
	FOREIGN KEY(session_id) REFERENCES table_sessions (id),
	FOREIGN KEY(requested_by) REFERENCES users (id),
	FOREIGN KEY(reviewed_by) REFERENCES users (id)
)ENGINE=InnoDB CHARSET=utf8mb4

;

CREATE INDEX ix_payment_requests_session_id ON payment_requests (session_id);


CREATE TABLE session_handovers (
	id INTEGER NOT NULL AUTO_INCREMENT,
	shift_id INTEGER NOT NULL,
	from_user INTEGER NOT NULL,
	to_user INTEGER NOT NULL,
	status VARCHAR(20) NOT NULL,
	note VARCHAR(1000) NOT NULL,
	snapshot TEXT NOT NULL,
	created_at DATETIME NOT NULL,
	accepted_at DATETIME,
	PRIMARY KEY (id),
	FOREIGN KEY(shift_id) REFERENCES shifts (id),
	FOREIGN KEY(from_user) REFERENCES users (id),
	FOREIGN KEY(to_user) REFERENCES users (id)
)ENGINE=InnoDB CHARSET=utf8mb4

;


CREATE TABLE session_tables (
	id INTEGER NOT NULL AUTO_INCREMENT,
	table_id INTEGER NOT NULL,
	session_id INTEGER NOT NULL,
	linked_at DATETIME NOT NULL,
	released_at DATETIME,
	PRIMARY KEY (id),
	FOREIGN KEY(table_id) REFERENCES dining_tables (id),
	FOREIGN KEY(session_id) REFERENCES table_sessions (id)
)ENGINE=InnoDB CHARSET=utf8mb4

;

CREATE INDEX ix_session_tables_table_id ON session_tables (table_id);

CREATE INDEX ix_session_tables_session_id ON session_tables (session_id);


CREATE TABLE order_items (
	id INTEGER NOT NULL AUTO_INCREMENT,
	order_id INTEGER NOT NULL,
	menu_item_id INTEGER NOT NULL,
	name VARCHAR(120) NOT NULL,
	unit VARCHAR(20) NOT NULL,
	station VARCHAR(20) NOT NULL,
	qty INTEGER NOT NULL,
	unit_price NUMERIC(12, 0) NOT NULL,
	note VARCHAR(500) NOT NULL,
	status VARCHAR(24) NOT NULL,
	updated_at DATETIME NOT NULL,
	pending_qty INTEGER,
	pending_reason VARCHAR(500) NOT NULL,
	PRIMARY KEY (id),
	CHECK (qty > 0),
	CHECK (unit_price >= 0),
	FOREIGN KEY(order_id) REFERENCES customer_orders (id),
	FOREIGN KEY(menu_item_id) REFERENCES menu_items (id)
)ENGINE=InnoDB CHARSET=utf8mb4

;

CREATE INDEX ix_order_items_order_id ON order_items (order_id);


CREATE TABLE item_changes (
	id INTEGER NOT NULL AUTO_INCREMENT,
	item_id INTEGER NOT NULL,
	actor_id INTEGER NOT NULL,
	detail TEXT NOT NULL,
	created_at DATETIME NOT NULL,
	PRIMARY KEY (id),
	FOREIGN KEY(item_id) REFERENCES order_items (id),
	FOREIGN KEY(actor_id) REFERENCES users (id)
)ENGINE=InnoDB CHARSET=utf8mb4

;


CREATE TABLE service_tasks (
	id INTEGER NOT NULL AUTO_INCREMENT,
	session_id INTEGER NOT NULL,
	item_id INTEGER,
	kind VARCHAR(24) NOT NULL,
	description VARCHAR(500) NOT NULL,
	affected_qty INTEGER NOT NULL,
	status VARCHAR(20) NOT NULL,
	resolution VARCHAR(500) NOT NULL,
	created_by INTEGER NOT NULL,
	resolved_by INTEGER,
	created_at DATETIME NOT NULL,
	resolved_at DATETIME,
	PRIMARY KEY (id),
	FOREIGN KEY(session_id) REFERENCES table_sessions (id),
	FOREIGN KEY(item_id) REFERENCES order_items (id),
	FOREIGN KEY(created_by) REFERENCES users (id),
	FOREIGN KEY(resolved_by) REFERENCES users (id)
)ENGINE=InnoDB CHARSET=utf8mb4

;

CREATE INDEX ix_service_tasks_session_id ON service_tasks (session_id);
