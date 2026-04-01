## Exercise : Understanding FastAPI Code Patterns 

## Understanding The Design Pattern Used 

## Layered Archtecture 

Request → Route → Dependency → Service → Repository → Database
                    ↓
                 Security (RBAC, Auth)
                    ↓
               Middleware (Timing)


## Summerized design patterns used in this code

This FastAPI code uses a layered, clean architecture that separates responsibilities into distinct patterns to make the system scalable and maintainable.
The Repository pattern handles all database interactions, keeping queries reusable and isolated, while the Service layer contains business logic like authentication so routes stay simple. 
Dependency injection (Depends) ties everything together by automatically providing resources such as database sessions and the current user. 
Authentication is implemented using JWT tokens, and access control is enforced through a role-based decorator (RBAC) that restricts routes (e.g., admin-only) without cluttering endpoint code. 
Supporting patterns like middleware handle cross-cutting concerns (e.g., request timing), and lifespan events manage startup and shutdown logic. Together, these patterns create a clean, testable, and production-ready structure where each part has a single responsibility and can evolve independently.

## Part 2 : Tracing Execution Flow 

## Step-by-step flowchat 

## High-Level Flow

Client Request
   ↓
Middleware (Timing)
   ↓
Dependency Injection (DB + Auth)
   ↓
JWT Decode → Get User
   ↓
RBAC Decorator (Admin Check)
   ↓
Route Function Executes
   ↓
Repository Fetches Data
   ↓
Response Returned
   ↓
Middleware Adds Header


## Step-by-Step Execution (Detailed)

-Request Enters FastAPI

Client sends request:
GET /admin/users/
Authorization: Bearer <token>

-Middleware Runs First

TimingMiddleware

start_time = datetime.utcnow()

## Starts tracking request duration

-FastAPI Resolves Dependencies
 - Dependency 1: Database Session
db: AsyncSession = Depends(get_db)
Creates DB session
Prepares it for use
- Dependency 2: Current User
current_user: User = Depends(get_current_user)

## This triggers the authentication flow 

## Authentication Flow (JWT)

Step 4.1: Extract Token

token = oauth2_scheme(request)

## Reads Authorization: Bearer <token>

Step 4.2: Decode Token
payload = jwt.decode(token, "SECRET_KEY")
username = payload.get("sub")

Step 4.3: Fetch User from DB
user_repo.get_by_username(db, username)



## Route Function Executes

async def list_users(...)

## Business Logic → Repository

users = user_repo.list(db, skip, limit)

## Fetch users from DB

- Response Serialization
response_model=List[UserSchema]

## Converts DB objects → JSON

- Middleware Finishes
process_time = ...
response.headers["X-Process-Time"]

- Adds timing header

## Final Response Sent

[
  {
    "id": 1,
    "username": "admin",
    "email": "...",
    "is_active": true
  }
]
- Sequence Diagram (Mental Model)
Client
  ↓
FastAPI App
  ↓
[Middleware: TimingMiddleware]
  ↓
[Dependency: get_db]
  ↓
[Dependency: get_current_user]
      ↓
   JWT Decode
      ↓
   UserRepository → DB
  ↓
[Decorator: requires_role("admin")]
      ↓
   Check is_superuser
  ↓
[Route: list_users]
      ↓
   UserRepository.list()
  ↓
Response Model Serialization
  ↓
[Middleware adds header]
  ↓
Client receives response



When a request is made to the /admin/users/ endpoint, it first passes through the middleware, which starts tracking the request time. 
FastAPI then resolves dependencies by creating a database session and running the get_current_user function, which extracts and decodes the JWT token to identify the user from the database. 
If authentication succeeds, the role-based access control decorator checks whether the user has admin privileges; if not, the request is rejected.
 If authorized, the route function executes and uses the repository layer to fetch users from the database. 
 The results are then serialized into the defined response model, returned to the client, and finally the middleware adds a timing header before completing the response.

## Final Insight 

This flow shows how FastAPI orchestrates everything automatically:

You don’t manually call auth, DB, or validation—
you declare them, and FastAPI builds the execution pipeline for you.


## Part 3 : Simplifying Complex Concepts

Here's the translation guide covering all three advanced patterns.

## Asynccontextmanager & lifespan 

explained through a restaurant prep analogy. The key insight is that yield physically splits one function into "before" and "after" — startup code above it, teardown code below it, requests served in between. The technical view covers why this replaced the deprecated @app.on_event pattern and how app.state carries resources across requests.



## Restaurant analogy(an example)

Think of a restaurant. Before the doors open, the staff do prep work — turning on the ovens, stocking the fridges. After closing, they clean up. lifespan is the same idea: it's code that runs once when your API server starts (setup), and once when it shuts down (teardown). Everything in between — the yield — is when real customers (requests) are being served.


-The problem it solves: 

You often need to set up expensive things once — a database connection pool, an ML model loaded into memory, a cache client — and cleanly shut them down when the server stops. Without lifespan, developers used to put this in global variables, which is messy.

-The @asynccontextmanager decorator turns a plain async def function into a context manager (something you can use with async with). FastAPI calls your lifespan function automatically — you don't call it yourself.


-The yield is the dividing line.

Code before yield = startup. Code after yield = shutdown. The yield itself is when your server runs and serves requests.


## TimingMiddleware 

explained through the airport security analogy. Every request walks through it, call_next(request) runs the actual route, and you get to stamp the response on the way out. The technical side covers ASGI middleware order, the class-based BaseHTTPMiddleware equivalent, and how exceptions propagate through the chain.

## Airport security analogy(an example)

-Middleware is like airport security

every passenger (request) goes through it before reaching their gate (route handler), and goes through it again on the way out (response). TimingMiddleware is a stopwatch that starts when a request arrives and stops when the response leaves, adding the elapsed time as a response header.

-Request comes in.

 The middleware intercepts it before any route handler sees it. It records the current time.
It calls await call_next(request) — this is like saying "okay, go process this request normally." The actual route handler runs and produces a response.


-The response comes back. 

The middleware calculates how long everything took, stamps that time onto a response header (X-Process-Time), then lets the response go to the client

## JWT auth flow (an example)

The hotel key card analogy. Five numbered steps from login through to an authenticated request hitting your route. The technical view explains the three-part JWT structure (header.payload.signature), why bcrypt is one-way, and the logout challenge unique to stateless tokens.

## Hotel key card analogy

JWT is like a hotel key card. When you check in (log in), the front desk (server) gives you a card. The card has your room number encoded on it. When you walk up to a door (protected route), the door reader (server) reads the card itself — it doesn't call the front desk to verify. The card is self-contained proof. It expires after a set time, so a lost card becomes useless automatically.

-User logs in.

They POST their username and password to /auth/token. The server checks the password against the stored bcrypt hash.

-Server creates a JWT.

It encodes the username (and expiry time) into a token string, signed with a secret key. The token looks like eyJ... — three base64 chunks separated by dots.

-Client stores the token (in memory or localStorage) and sends it with every subsequent request in the header: Authorization: Bearer eyJ...

-Server verifies the token on each request

it decodes the JWT using the same secret key, checks it hasn't expired, and extracts the username. No database lookup needed.

-The route runs with the authenticated user injected via Depends(get_current_user).


## Part 4 : Building Understanding Through Implementation

## Implementing a new feature to the Codebase

Implementation (Following Existing Patterns)

Step 1: Log Model

class Log(Base):
    __tablename__ = "logs"
    
    id: int
    user_id: int
    action: str
    timestamp: datetime

Step 2: Log Repository

class LogRepository(Repository[Log]):
    async def create_log(self, db: AsyncSession, user_id: int, action: str):
        log = Log()
        log.user_id = user_id
        log.action = action
        log.timestamp = datetime.utcnow()
        
        db.add(log)
        await db.commit()
        return log

Step 3: Log Service

class LogService:
    def __init__(self, repo: LogRepository):
        self.repo = repo

    async def log_action(self, db: AsyncSession, user_id: int, action: str):
        return await self.repo.create_log(db, user_id, action)

Step 4: Integrate Into Existing Flow

@app.post("/token")
async def login(username: str, password: str, db: AsyncSession = Depends(get_db)):
    user_repo = UserRepository(User)
    user_service = UserService(user_repo)
    log_service = LogService(LogRepository(Log))

    user = await user_service.authenticate_user(db, username, password)

    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # LOG LOGIN
    await log_service.log_action(db, user.id, "login")

    token = user_service.create_access_token({"sub": user.username})
    return {"access_token": token}

To implement a logging system that fits the existing FastAPI architecture, you extend the same layered patterns by introducing a Log model, a LogRepository for database interactions, and a LogService for handling logging logic. Using dependency injection, the logging service can be cleanly integrated into routes like login and admin endpoints, where actions such as successful logins or viewing users are recorded. This approach keeps routes simple while ensuring all logging behavior is centralized and reusable. Optionally, logging can be improved by running it in the background to avoid slowing down responses. Overall, the feature aligns with the existing design by maintaining separation of concerns, scalability, and consistency across the codebase.


## Reflection Answers 

Implementing the logging feature makes the overall architecture much clearer because it forces you to work within each layer instead of bypassing them. You start to see how responsibilities are divided—routes handle requests, services handle logic, and repositories handle data access—and how adding a new feature means touching each layer in a clean, predictable way. Instead of writing everything in one place, you plug into an existing structure, which reinforces how scalable and maintainable the system is.

The most useful design patterns in the original code are the repository pattern, dependency injection, and service layer. The repository pattern simplifies database access and avoids duplication, while dependency injection makes it easy to reuse components like database sessions or authentication logic across different parts of the app. The service layer is especially helpful because it keeps business logic separate from routes, making the code easier to test and extend.

To explain it simply to a colleague: the repository pattern is like a dedicated “data handler” that knows how to talk to the database, so the rest of your code doesn’t need to worry about queries. Dependency injection, on the other hand, is a way of saying “this function needs certain tools (like a database or user), and instead of creating them itself, they are provided automatically,” which keeps things flexible and loosely coupled.

Tracing the execution flow was key because it showed exactly where each piece of logic runs during a request. By understanding that dependencies run before the route, decorators handle authorization, and the route executes last, it became clear where to insert logging—either after authentication, inside the service layer, or at the route level for specific actions. Without tracing the flow, it would be easy to put logging in the wrong place or duplicate it unnecessarily.



