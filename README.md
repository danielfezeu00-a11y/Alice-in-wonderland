# 📚 Alice Project – README

## 📝 Commit Norm
Format:  
```bash
"Type (file_name): what you did exactly"

Exemple:
"Delete (test.py): remove useless file"
```

## First time opening the project
If this is your first time opening the project, you must **build the Docker image** and **run the container**:  
```bash
docker build -t alicia .
docker run alicia "command"
```
If the book image has already been built, you only need to run:
```bash
docker run alicia "command"
```
Exemple:
```bash
docker run alicia --lexdiv 1
```

## Organizing bookworm.py

### 🔹 Beginning of an exercise
To mark the start of an exercise:
```bash
First line: separator 
# ==============================================================================
Second line: exercise number and name

Exemple :
# ==============================================================================
# 1- Lexical diversity measurements
```
### 🔹End of an exercise

To mark the end of an exercise:
```bash
# ==============================================================================
```

### 🔹 Creating a session within an exercise

To separate different sections inside the same exercise:

```bash
# ------------------------------------------------------------------------------
```