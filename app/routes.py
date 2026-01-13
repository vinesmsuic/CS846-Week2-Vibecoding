import sys
import os
import logging

# Ensure the app directory is in the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from app.models import Post, User, Reply
from app.database import get_db
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from datetime import timedelta, datetime
from jose import jwt
from passlib.context import CryptContext

router = APIRouter()

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Add security and hashing utilities
SECRET_KEY = "your_secret_key"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    truncated_password = password[:72]  # Truncate password to 72 characters
    return pwd_context.hash(truncated_password)

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

@router.post("/login")
async def login(request: Request, db: Session = Depends(get_db)):
    data = await request.json()
    username = data.get("username")
    password = data.get("password")
    logger.info(f"Login attempt for username: {username}")
    logger.info(f"Password provided: {password}")
    user = db.query(User).filter(User.username == username).first()
    if user:
        logger.info(f"Password in database: {user.password_hash}")
    if not user:
        logger.info("User not found in the database.")
    if not user or not verify_password(password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid username or password")

    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    logger.info(f"User {username} logged in successfully.")
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/create_post")
def create_post(content: str, user_id: int, db: Session = Depends(get_db)):
    logger.info(f"User {user_id} is creating a post.")
    print(f"Debug: User ID {user_id} exists: {db.query(User).filter(User.id == user_id).first() is not None}")
    
    if len(content) > 280:
        raise HTTPException(status_code=400, detail="Post content exceeds the character limit.")

    new_post = Post(content=content, user_id=user_id)
    db.add(new_post)
    db.commit()
    db.refresh(new_post)
    logger.info(f"Post created successfully with ID: {new_post.id}")
    return {"message": "Post created successfully!", "post": new_post}

@router.get("/feed")
def feed(page: int = 1, db: Session = Depends(get_db)):
    posts = db.query(Post).order_by(Post.timestamp.desc()).offset((page - 1) * 10).limit(10).all()
    feed_data = []
    for post in posts:
        replies = db.query(Reply).filter(Reply.post_id == post.id).all()
        feed_data.append({
            "id": post.id,
            "content": post.content,
            "likes": post.likes,
            "replies": [{"id": reply.id, "content": reply.content} for reply in replies]
        })
    return {"posts": feed_data}

@router.post("/like_post")
def like_post(post_id: int, db: Session = Depends(get_db)):
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found.")

    if not hasattr(post, 'likes'):
        post.likes = 0

    post.likes += 1
    db.commit()
    db.refresh(post)
    logger.info(f"Post ID {post_id} liked. Total likes: {post.likes}")
    return {"message": "Post liked successfully!", "likes": post.likes}

@router.post("/reply_to_post")
def reply_to_post(content: str, post_id: int, user_id: int, db: Session = Depends(get_db)):
    logger.info(f"User {user_id} is replying to post {post_id}.")
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found.")

    reply = Reply(content=content, post_id=post_id, user_id=user_id)
    db.add(reply)
    db.commit()
    db.refresh(reply)
    logger.info(f"Reply added successfully with ID: {reply.id} to post ID: {post_id}")
    return {"message": "Reply added successfully!", "reply": reply}

@router.get("/user_profile/{user_id}")
def user_profile(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found.")

    posts = db.query(Post).filter(Post.user_id == user_id).order_by(Post.timestamp.desc()).all()
    return {"username": user.username, "email": user.email, "posts": posts}

@router.post("/register")
async def register_user(request: Request, db: Session = Depends(get_db)):
    data = await request.json()
    username = data.get("username")
    email = data.get("email")  # Added email field
    password = data.get("password")

    if not email:
        raise HTTPException(status_code=400, detail="Email is required")

    existing_user = db.query(User).filter(User.username == username).first()
    print(f"Existing user check result: {existing_user}")  # Debug log
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already taken")

    hashed_password = get_password_hash(password)
    new_user = User(username=username, email=email, password_hash=hashed_password)  # Added email field
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    logger.info(f"User registered successfully with username: {username}, email: {email}")
    return {"message": "User registered successfully", "user_id": new_user.id}

@router.get("/posts")
def get_posts(db: Session = Depends(get_db)):
    posts = db.query(Post).all()
    return posts

@router.post("/posts")
async def create_post(request: Request, db: Session = Depends(get_db)):
    data = await request.json()
    content = data.get("content")
    user_id = data.get("user_id")

    if not content or not user_id:
        raise HTTPException(status_code=400, detail="Content and user_id are required")

    new_post = Post(content=content, user_id=user_id)
    db.add(new_post)
    db.commit()
    db.refresh(new_post)
    logger.info(f"Post created successfully with ID: {new_post.id} by user ID: {user_id}")
    return {"message": "Post created successfully!", "post": new_post}