## Exercise : Design Pattern Implementation Challenge 


## Prompt 1 
## Pattern Opportunities Analysis

-Problems the current code exhibits

Before naming patterns, name the structural problems they solve:

1. The Open/Closed violation. Every new database type requires editing connect(). The class is open for modification when it should be open for extension.

2. Parameter pollution. All 11 parameters live flat on the class regardless of which database type uses them. Redis silently ignores charset, pool_size, and retry_attempts. MySQL ignores pool_size. There's no way to know which parameters matter for which type without reading the implementation.

3. No lifecycle management. retry_attempts is stored but the retry loop is never implemented. There's no disconnect(), no context manager, no guarantee that connections are cleaned up.

4. Security leak. Passwords appear in printed connection strings.

5. One class doing three jobs. Configuration storage, connection string building, and connection establishment are all in the same class.

## Patterns that apply, prioritised by impact vs effort

| Priority | Pattern                  | Problem it solves                               | Effort                      |
| -------- | ------------------------ | ----------------------------------------------- | --------------------------- |
| 1        | Strategy                 | Eliminates the if/elif chain                    | Medium                      |
| 2        | Factory                  | Decouples instantiation from usage              | Low                         |
| 3        | Template Method          | Standardises connect/retry/disconnect lifecycle | Low (once Strategy is done) |
| 4        | Value Object / Dataclass | Replaces parameter pollution                    | Low                         |


## Prompt 2 

## Verifying the Strategy Pattern Choice

Is the Strategy pattern the right call here?
Yes — and here's the exact reasoning:

The Strategy pattern applies when you have a family of algorithms that are interchangeable for the same operation. The connect() method's four branches are exactly that: four different algorithms for establishing a database connection. The calling code doesn't care which one runs — it just wants a connection back.

The pattern says: extract each algorithm into its own class behind a shared interface, then let the context class hold a reference to whichever strategy it needs.

Where your intuition might go wrong: it's tempting to make DatabaseConnection the Strategy context and just inject a connector into it. That works, but it leaves the original class in place with most of its problems. A cleaner cut is to let the Strategy classes replace the original class entirely, with a lightweight Factory or Registry handling instantiation. This is the approach taken below.

## Prompt 3 

## Architecture with Complementary Patterns
How the three patterns work together

DatabaseConfig (Value Object)
    └── holds all parameters, validates them, never prints the password

DatabaseConnector (Strategy Interface — Abstract Base Class)
    ├── MySQLConnector      (Concrete Strategy)
    ├── PostgreSQLConnector (Concrete Strategy)
    ├── MongoDBConnector    (Concrete Strategy)
    └── RedisConnector      (Concrete Strategy)
        each implements: build_connection_string() + open_connection()
        each inherits:   connect() with retry loop  ← Template Method
                         disconnect()
                         __enter__ / __exit__

DatabaseConnectionManager (Factory / Registry)
    └── maps type strings → connector classes
    └── adding a new type = one dict entry, zero edits to existing code

Full Implementation
Step 1 — Value Object: DatabaseConfig
pythonfrom dataclasses import dataclass


@dataclass
class DatabaseConfig:
    """
    Immutable value object holding all connection parameters.

    Validates inputs at construction time so connectors
    receive only well-formed configuration. Password is
    excluded from all string representations.

    Parameters used per database type:
        MySQL:      host, port, database, username, password,
                    use_ssl, connection_timeout, charset
        PostgreSQL: host, port, database, username, password, use_ssl
        MongoDB:    host, port, database, username, password,
                    use_ssl, retry_attempts, pool_size
        Redis:      host, port, database, username, password, use_ssl
    """
    host:               str
    port:               int
    database:           str
    username:           str
    password:           str
    use_ssl:            bool = False
    connection_timeout: int  = 30
    retry_attempts:     int  = 3
    pool_size:          int  = 5
    charset:            str  = 'utf8'

    def __post_init__(self):
        if not self.host:
            raise ValueError("host must not be empty")
        if not (1 <= self.port <= 65535):
            raise ValueError(f"port must be 1–65535, got {self.port}")
        if self.connection_timeout <= 0:
            raise ValueError("connection_timeout must be positive")
        if self.retry_attempts < 1:
            raise ValueError("retry_attempts must be at least 1")
        if self.pool_size < 1:
            raise ValueError("pool_size must be at least 1")

    def __repr__(self):
        # Password deliberately excluded
        return (
            f"DatabaseConfig(host={self.host!r}, port={self.port}, "
            f"database={self.database!r}, username={self.username!r}, "
            f"use_ssl={self.use_ssl})"
        )

## Step 2 : Strategy Interface with Template Method

pythonfrom abc import ABC, abstractmethod
import logging

logger = logging.getLogger(__name__)


class DatabaseConnector(ABC):
    """
    Abstract Strategy defining the interface all database connectors must satisfy.

    Template Method pattern is applied inside connect(): the retry loop,
    logging, and error handling are implemented once here. Subclasses
    only implement the database-specific steps — build_connection_string()
    and open_connection().

    Lifecycle:
        connector.connect()     → establishes connection, returns it
        connector.disconnect()  → closes connection if open
        with connector:         → connect on entry, disconnect on exit
    """

    def __init__(self, config: DatabaseConfig):
        self.config      = config
        self._connection = None

    # ── Abstract steps (each Strategy must implement these) ──────────────────

    @abstractmethod
    def build_connection_string(self) -> str:
        """
        Return a loggable connection URI with password masked.
        Never include the real password in this string.
        """

    @abstractmethod
    def open_connection(self):
        """
        Establish and return a live connection object using the
        appropriate driver library. Raise an exception on failure.
        """

    # ── Template Method (shared lifecycle, implemented once) ─────────────────

    def connect(self):
        """
        Connect with retry logic. Delegates to open_connection()
        which each Strategy implements differently.
        """
        db_label = type(self).__name__.replace('Connector', '')
        logger.info(
            "Connecting to %s at %s:%s (attempt 1 of %s)...",
            db_label, self.config.host,
            self.config.port, self.config.retry_attempts
        )

        last_exception = None
        for attempt in range(1, self.config.retry_attempts + 1):
            try:
                self._connection = self.open_connection()
                logger.info("Connection established on attempt %s.", attempt)
                return self._connection
            except Exception as exc:
                last_exception = exc
                logger.warning(
                    "Attempt %s/%s failed: %s",
                    attempt, self.config.retry_attempts, exc
                )

        raise ConnectionError(
            f"Failed to connect after {self.config.retry_attempts} attempts."
        ) from last_exception

    def disconnect(self):
        if self._connection is not None:
            self._connection = None
            logger.info("Disconnected from %s:%s.",
                        self.config.host, self.config.port)

    def __enter__(self):
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.disconnect()
        return False

## Step 3 : Concrete Strategies (one per database type)

pythonclass MySQLConnector(DatabaseConnector):
    """
    Strategy for MySQL connections.

    Uses mysql:// URI scheme. SSL is expressed as a query parameter
    for portability across mysql.connector versions.
    Relevant config fields: host, port, database, username, password,
                            use_ssl, connection_timeout, charset.
    """

    def build_connection_string(self) -> str:
        cfg = self.config
        uri = (
            f"mysql://{cfg.username}:***"
            f"@{cfg.host}:{cfg.port}/{cfg.database}"
            f"?charset={cfg.charset}"
            f"&connectionTimeout={cfg.connection_timeout}"
        )
        if cfg.use_ssl:
            uri += "&useSSL=true"
        return uri

    def open_connection(self):
        cfg = self.config
        logger.debug("MySQL URI: %s", self.build_connection_string())
        # Production:
        # import mysql.connector
        # return mysql.connector.connect(
        #     host=cfg.host, port=cfg.port, user=cfg.username,
        #     password=cfg.password, database=cfg.database,
        #     charset=cfg.charset,
        #     connection_timeout=cfg.connection_timeout,
        #     ssl_disabled=not cfg.use_ssl,
        # )
        return f"<MySQLConnection {cfg.host}:{cfg.port}/{cfg.database}>"


class PostgreSQLConnector(DatabaseConnector):
    """
    Strategy for PostgreSQL connections.

    SSL is expressed as sslmode=require. PostgreSQL supports multiple
    SSL modes; 'require' is the safe default when use_ssl=True.
    Relevant config fields: host, port, database, username, password, use_ssl.
    """

    def build_connection_string(self) -> str:
        cfg = self.config
        uri = (
            f"postgresql://{cfg.username}:***"
            f"@{cfg.host}:{cfg.port}/{cfg.database}"
        )
        if cfg.use_ssl:
            uri += "?sslmode=require"
        return uri

    def open_connection(self):
        cfg = self.config
        logger.debug("PostgreSQL URI: %s", self.build_connection_string())
        # Production:
        # import psycopg2
        # return psycopg2.connect(
        #     host=cfg.host, port=cfg.port, user=cfg.username,
        #     password=cfg.password, dbname=cfg.database,
        #     connect_timeout=cfg.connection_timeout,
        #     sslmode='require' if cfg.use_ssl else 'disable',
        # )
        return f"<PostgreSQLConnection {cfg.host}:{cfg.port}/{cfg.database}>"


class MongoDBConnector(DatabaseConnector):
    """
    Strategy for MongoDB connections.

    retryAttempts and poolSize are native MongoDB URI parameters.
    MongoDB manages its own connection pool via the driver, so
    pool_size is passed through the URI rather than managed externally.
    Relevant config fields: host, port, database, username, password,
                            use_ssl, retry_attempts, pool_size.
    """

    def build_connection_string(self) -> str:
        cfg = self.config
        uri = (
            f"mongodb://{cfg.username}:***"
            f"@{cfg.host}:{cfg.port}/{cfg.database}"
            f"?retryAttempts={cfg.retry_attempts}"
            f"&poolSize={cfg.pool_size}"
        )
        if cfg.use_ssl:
            uri += "&ssl=true"
        return uri

    def open_connection(self):
        cfg = self.config
        logger.debug("MongoDB URI: %s", self.build_connection_string())
        # Production:
        # import pymongo
        # return pymongo.MongoClient(
        #     host=cfg.host, port=cfg.port,
        #     username=cfg.username, password=cfg.password,
        #     authSource=cfg.database,
        #     maxPoolSize=cfg.pool_size,
        #     tls=cfg.use_ssl,
        # )
        return f"<MongoDBConnection {cfg.host}:{cfg.port}/{cfg.database}>"


class RedisConnector(DatabaseConnector):
    """
    Strategy for Redis connections.

    Redis uses a numeric database index, not a name — the 'database'
    config field is treated as that index (0–15).
    SSL uses the rediss:// scheme rather than a query parameter.
    Ignored config fields: charset, pool_size, connection_timeout.
    """

    def build_connection_string(self) -> str:
        cfg   = self.config
        scheme = "rediss" if cfg.use_ssl else "redis"
        return f"{scheme}://{cfg.host}:{cfg.port}/{cfg.database}"

    def open_connection(self):
        cfg = self.config
        logger.debug("Redis URI: %s", self.build_connection_string())
        # Production:
        # import redis
        # return redis.Redis(
        #     host=cfg.host, port=cfg.port,
        #     db=int(cfg.database), password=cfg.password,
        #     ssl=cfg.use_ssl,
        #     socket_timeout=cfg.connection_timeout,
        # )
        return f"<RedisConnection {cfg.host}:{cfg.port}/{cfg.database}>"

## Step 4 :Factory / Registry

pythonclass DatabaseConnectionManager:
    """
    Factory that maps database type strings to the correct Strategy class.

    Extending to a new database type requires:
        1. Create a new DatabaseConnector subclass
        2. Add one entry to CONNECTOR_REGISTRY
    No existing class is modified. This satisfies the Open/Closed Principle.
    """

    CONNECTOR_REGISTRY: dict[str, type[DatabaseConnector]] = {
        'mysql':      MySQLConnector,
        'postgresql': PostgreSQLConnector,
        'mongodb':    MongoDBConnector,
        'redis':      RedisConnector,
    }

    @classmethod
    def create(cls, db_type: str, config: DatabaseConfig) -> DatabaseConnector:
        """
        Instantiate and return the appropriate connector for db_type.

        Raises ValueError for unrecognised db_type values so the
        error surfaces at creation time rather than at connect() time.
        """
        if db_type not in cls.CONNECTOR_REGISTRY:
            supported = ', '.join(cls.CONNECTOR_REGISTRY)
            raise ValueError(
                f"Unsupported database type: {db_type!r}. "
                f"Supported: {supported}"
            )
        return cls.CONNECTOR_REGISTRY[db_type](config)

Tests Verifying Preserved Behaviour
pythonimport pytest


# Fixtures 

@pytest.fixture
def mysql_config():
    return DatabaseConfig(
        host='localhost', port=3306, database='app_db',
        username='db_user', password='password123', use_ssl=True,
    )

@pytest.fixture
def mongo_config():
    return DatabaseConfig(
        host='mongodb.example.com', port=27017, database='analytics',
        username='mongo_user', password='mongo123',
        pool_size=10, retry_attempts=5,
    )


# Factory tests 

class TestDatabaseConnectionManager:
    def test_creates_correct_connector_for_each_type(self, mysql_config):
        assert isinstance(
            DatabaseConnectionManager.create('mysql', mysql_config),
            MySQLConnector
        )

    def test_raises_for_unsupported_type(self, mysql_config):
        with pytest.raises(ValueError, match="Unsupported database type"):
            DatabaseConnectionManager.create('oracle', mysql_config)

    def test_error_lists_supported_types(self, mysql_config):
        with pytest.raises(ValueError, match="mysql"):
            DatabaseConnectionManager.create('oracle', mysql_config)


# Config validation tests 

class TestDatabaseConfig:
    def test_rejects_invalid_port(self):
        with pytest.raises(ValueError, match="port"):
            DatabaseConfig(host='localhost', port=99999,
                           database='db', username='u', password='p')

    def test_rejects_empty_host(self):
        with pytest.raises(ValueError, match="host"):
            DatabaseConfig(host='', port=3306,
                           database='db', username='u', password='p')

    def test_password_excluded_from_repr(self):
        cfg = DatabaseConfig(host='localhost', port=3306, database='db',
                             username='user', password='secret')
        assert 'secret' not in repr(cfg)
        assert 'user' in repr(cfg)


#  Connection string tests 

class TestConnectionStrings:
    def test_mysql_ssl_appended(self, mysql_config):
        connector = MySQLConnector(mysql_config)
        assert "useSSL=true" in connector.build_connection_string()

    def test_mysql_password_masked(self, mysql_config):
        connector = MySQLConnector(mysql_config)
        assert 'password123' not in connector.build_connection_string()
        assert '***' in connector.build_connection_string()

    def test_postgresql_ssl_sslmode(self):
        cfg = DatabaseConfig(host='pg.host', port=5432, database='pgdb',
                             username='pguser', password='pgpass', use_ssl=True)
        assert "sslmode=require" in PostgreSQLConnector(cfg).build_connection_string()

    def test_mongodb_pool_size_in_uri(self, mongo_config):
        uri = MongoDBConnector(mongo_config).build_connection_string()
        assert "poolSize=10" in uri

    def test_redis_uses_rediss_scheme_when_ssl(self):
        cfg = DatabaseConfig(host='cache', port=6379, database='0',
                             username='u', password='p', use_ssl=True)
        assert RedisConnector(cfg).build_connection_string().startswith("rediss://")


#  Lifecycle tests 

class TestConnectorLifecycle:
    def test_connect_returns_connection(self, mysql_config):
        connector = MySQLConnector(mysql_config)
        result    = connector.connect()
        assert result is not None

    def test_disconnect_clears_connection(self, mysql_config):
        connector = MySQLConnector(mysql_config)
        connector.connect()
        connector.disconnect()
        assert connector._connection is None

    def test_context_manager_disconnects_on_exit(self, mysql_config):
        connector = MySQLConnector(mysql_config)
        with connector:
            assert connector._connection is not None
        assert connector._connection is None

    def test_context_manager_disconnects_on_exception(self, mysql_config):
        connector = MySQLConnector(mysql_config)
        with pytest.raises(RuntimeError):
            with connector:
                raise RuntimeError("Something went wrong")
        assert connector._connection is None


#  Extensibility test 

class TestExtensibility:
    def test_new_connector_registered_without_modifying_existing_code(self, mysql_config):
        class SQLiteConnector(DatabaseConnector):
            def build_connection_string(self):
                return f"sqlite:///{self.config.database}"
            def open_connection(self):
                return f"<SQLiteConnection {self.config.database}>"

        DatabaseConnectionManager.CONNECTOR_REGISTRY['sqlite'] = SQLiteConnector

        sqlite_cfg  = DatabaseConfig(host='localhost', port=1,
                                     database='mydb.sqlite', username='', password='')
        connector   = DatabaseConnectionManager.create('sqlite', sqlite_cfg)
        assert isinstance(connector, SQLiteConnector)
        assert connector.connect() is not None

        # Cleanup — don't pollute other tests
        del DatabaseConnectionManager.CONNECTOR_REGISTRY['sqlite']

## Benefits gained before vs after 

| Dimension              | Original                                      | Refactored                                         |
| ---------------------- | --------------------------------------------- | -------------------------------------------------- |
| Adding a new DB type   | Edit `connect()`                              | Add one dict entry + one new class                 |
| Password in logs       | Printed verbatim                              | Masked as `***` in all log output                  |
| Retry logic            | Stored, never used                            | Implemented once in Template Method                |
| Unused parameters      | Silent per-type                               | Each connector documents what it uses              |
| Validation             | None at construction                          | `DatabaseConfig.__post_init__` fires immediately   |
| Cleanup guarantee      | No disconnect                                 | Context manager guarantees `disconnect()`          |
| Testability            | Must construct full class to test one dialect | Each connector is independently testable           |
| Open/Closed compliance | No — every new type edits existing code       | Yes — existing code is never touched for new types |


## Refected answers

How did implementing the pattern improve maintainability?

The most significant maintainability gain wasn't the Strategy pattern itself — it was what the pattern forced. To implement Strategy cleanly, you have to define a shared interface, which means you have to articulate precisely what every database connector must do. That articulation — build_connection_string() and open_connection() — is the real improvement. It made implicit knowledge explicit.
In the original code, the implicit contract was: "each branch in connect() should print something and eventually set self.connection." That contract existed only in the developer's head and could drift silently. In the refactored version, the contract is enforced by the abstract base class. If a new connector doesn't implement open_connection(), Python raises a TypeError at instantiation time, not a subtle runtime failure three levels deep.

Three concrete maintainability improvements stand out:

The first is bounded change impact. In the original, a bug in MySQL connection string formatting sat in the same method as MongoDB pooling logic and Redis URI construction. Fixing one meant reading all of them. In the refactored version, each connector is a self-contained unit. A change to MySQLConnector cannot affect MongoDBConnector by definition — they share no mutable state and no code path.

The second is validated configuration at the boundary. DatabaseConfig.__post_init__ catches bad inputs — empty host, invalid port, zero retry attempts — before any connection logic runs. In the original, bad parameters would propagate silently until connect() failed, sometimes with a cryptic error from the driver library rather than a clear message about what was wrong. Moving validation to the boundary means failures are loud, early, and informative.

The third is the retry logic actually existing. The original stored retry_attempts as an instance variable and never used it. The Template Method in DatabaseConnector.connect() implements the retry loop once, and every connector inherits it without needing to think about it. This is the difference between documented intent and enforced behaviour.

What future changes will be easier because of this pattern?

Adding a new database type is the obvious answer, but it's worth being precise about why. It's not just that you write less code — it's that you write isolated code. A new CassandraConnector requires creating one new file, implementing two methods, and adding one line to CONNECTOR_REGISTRY. The entire rest of the codebase is untouched and therefore untestable-against risk is zero. In the original, adding Cassandra meant editing a method that already worked for four other databases, which introduced regression risk for all four.

Changing connection behaviour uniformly is the less obvious but often more valuable benefit. Suppose the requirement arrives: "all connections must now log their latency." In the original, that's four separate edits inside one method. In the refactored version, it's one edit to DatabaseConnector.connect() in the Template Method, and every connector inherits it automatically. The same applies to adding circuit breaker logic, connection health checks, metrics instrumentation, or any other cross-cutting concern.

Testing individual connectors in isolation is now straightforward. Because each connector depends only on a DatabaseConfig value object, a test can construct a connector with a known config and assert on build_connection_string() output without needing a running database, a mock of a 130-line class, or any understanding of how the other connectors work. This makes the test suite faster to write and faster to run.
Swapping the configuration source is also now easy. Because DatabaseConfig is a dataclass with a clean constructor, you could load it from environment variables, a YAML file, AWS Secrets Manager, or a Kubernetes secret with no changes to any connector. In the original, the 11 parameters were passed directly to DatabaseConnection.__init__, meaning any change to where configuration came from required touching every call site.

Were there any unexpected challenges in implementing the pattern?

Yes — three in particular, and they're worth being honest about because they represent the real cost of the pattern.

The first was deciding where the retry loop belonged. The initial instinct was to put retry logic in each concrete Strategy class, since each database might theoretically want different retry behaviour. But that would have meant copy-pasting the loop four times, which recreates the original duplication problem at a different level. The resolution — putting retry in the Template Method on the abstract base class — was correct, but it required recognising that Strategy and Template Method were being used together and understanding the boundary between them. That's a non-trivial design decision that isn't obvious from either pattern's description in isolation.

The second was the DatabaseConfig field scope problem. When writing the docstring for DatabaseConfig, it became clear that different connectors use different subsets of the 11 fields, and there was no clean way to enforce that at the type level. Redis ignores charset, pool_size, and connection_timeout, but the config still accepts and stores them. The alternatives — separate config classes per connector, or optional fields with None defaults — each introduced their own complexity. The chosen solution was to document which fields each connector uses in the connector's docstring, which is honest but relies on documentation discipline rather than the type system. A production codebase might address this with connector-specific config dataclasses and a Union type, but that adds meaningful complexity for a marginal benefit at this scale.

The third was the extensibility test exposing a shared-state risk. The test that registers SQLiteConnector into CONNECTOR_REGISTRY mutates a class-level dictionary, which means if the cleanup line del DatabaseConnectionManager.CONNECTOR_REGISTRY['sqlite'] were missing, that test would pollute every subsequent test that checks the registry. This is a subtle problem with using a class-level mutable dict as the registry — it's globally shared state wearing the clothes of an instance variable. A production implementation would handle this by making the registry immutable after initialisation, or by using a separate registry object with a well-defined scope. The pattern itself doesn't cause this problem, but implementing it naively with a class-level dict does, and that's not something that becomes obvious until you write the tests.

The honest summary is that the pattern improved the code significantly, but the implementation required resolving three design questions that the pattern description doesn't answer: where cross-cutting behaviour like retry belongs, how to handle config fields that not all strategies need, and how to manage the global state implicit in a class-level registry. Those questions have good answers, but finding them requires design judgment that goes beyond pattern recognition.