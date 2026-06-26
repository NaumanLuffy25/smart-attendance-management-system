import json
import math


def parse_signature(value):
    if not value:
        return []
    if isinstance(value, str):
        try:
            value = json.loads(value)
        except json.JSONDecodeError:
            return []
    return [float(item) for item in value if isinstance(item, (int, float))]


def cosine_similarity(left, right):
    if not left or not right or len(left) != len(right):
        return 0
    dot = sum(a * b for a, b in zip(left, right))
    left_norm = math.sqrt(sum(a * a for a in left))
    right_norm = math.sqrt(sum(b * b for b in right))
    if not left_norm or not right_norm:
        return 0
    return max(0, min(1, dot / (left_norm * right_norm)))


def find_best_match(signature, users):
    candidate = parse_signature(signature)
    best_user = None
    best_score = 0
    for user in users:
        stored = parse_signature(user.face_signature)
        score = cosine_similarity(candidate, stored)
        if score > best_score:
            best_user = user
            best_score = score
    if not best_user:
        return None
    return best_user, best_score


def liveness_score(signatures):
    vectors = [parse_signature(signature) for signature in signatures]
    vectors = [vector for vector in vectors if vector]
    if len(vectors) < 3:
        return 0
    changes = []
    for index in range(1, len(vectors)):
        changes.append(1 - cosine_similarity(vectors[index - 1], vectors[index]))
    return max(0, min(1, sum(changes) / len(changes) * 6))
