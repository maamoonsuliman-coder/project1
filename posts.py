import os
import sys

import requests

API_URL = os.environ.get("API_URL", "https://jsonplaceholder.typicode.com").rstrip("/")
TIMEOUT = 10

def list_posts():
    r = requests.get(f"{API_URL}/posts", timeout=TIMEOUT)
    r.raise_for_status()
    return r.json()


def get_post(post_id):
    r = requests.get(f"{API_URL}/posts/{post_id}", timeout=TIMEOUT)
    if r.status_code == 404:
        return None
    r.raise_for_status()
    return r.json()


def create_post(title, body, user_id):
    payload = {"title": title, "body": body, "userId": user_id}
    r = requests.post(f"{API_URL}/posts", json=payload, timeout=TIMEOUT)
    r.raise_for_status()
    return r.status_code, r.json()


def delete_post(post_id):
    r = requests.delete(f"{API_URL}/posts/{post_id}", timeout=TIMEOUT)
    if r.status_code == 404:
        return None
    r.raise_for_status()
    return r.status_code

def ask_id(prompt, allow_empty=False):
    while True:
        text = input(prompt).strip()
        if not text and allow_empty:
            return None
        if text.isascii() and text.isdigit() and int(text) > 0:
            return int(text)
        print("  id must be a whole number above 0")


def ask_user_id(prompt):
    while True:
        text = input(prompt).strip()
        if text.isascii() and text.isdigit() and int(text) > 0:
            return int(text)
        print("  user id must be a whole number above 0")


def ask_text(prompt, name):
    while True:
        text = input(prompt).strip()
        if text:
            return text
        print(f"  {name} can't be empty")

def print_post(post):
    print(f"Post {post['id']} by user {post['userId']}")
    print(f"Title: {post['title']}")
    print()
    print(post["body"])


def handle_get():
    post_id = ask_id("Post id (press Enter for all posts): ", allow_empty=True)
    if post_id is None:
        posts = list_posts()
        print(f"{len(posts)} posts. The first 5:")
        for i, post in enumerate(posts[:5], start=1):
            print(f"  {i}. {post['title']}")
        return
    post = get_post(post_id)
    if post is None:
        print(f"Post {post_id} not found.")
    else:
        print_post(post)


def handle_post():
    title = ask_text("Title: ", "title")
    body = ask_text("Body: ", "body")
    user_id = ask_user_id("User id: ")
    status, created = create_post(title, body, user_id)
    print(f"Created post {created['id']} (status {status}).")
    print_post(created)


def handle_delete():
    post_id = ask_id("Post id to delete: ")
    status = delete_post(post_id)
    if status is None:
        print(f"Post {post_id} not found.")
    else:
        print(f"Deleted post {post_id} (status {status}).")
        print("Note: JSONPlaceholder only pretends. GET it again and it's still there.")


HANDLERS = {"GET": handle_get, "POST": handle_post, "DELETE": handle_delete}


def main():
    print(f"Posts client for {API_URL}")
    try:
        while True:
            print()
            choice = input("Method (GET, POST, DELETE) or Q to quit: ").strip().upper()
            if choice == "Q":
                print("Bye!")
                return 0
            handler = HANDLERS.get(choice)
            if handler is None:
                print("  please type GET, POST or DELETE")
                continue
            try:
                handler()
            except requests.RequestException as e:
                print(f"error: request failed: {e}", file=sys.stderr)
    except (KeyboardInterrupt, EOFError):
        print()
        return 0


if __name__ == "__main__":
    sys.exit(main())