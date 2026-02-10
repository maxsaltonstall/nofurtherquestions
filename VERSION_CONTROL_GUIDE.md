# Version Control Guide

## Repository Structure

This repository follows a standard AWS SAM + Static Frontend structure:

```
nofurtherquestions/
├── src/                    # Lambda function code
│   └── lambda_function.py
├── frontend/               # Static web assets
│   ├── index.html
│   ├── app.js
│   └── style.css
├── scripts/                # Deployment & data management scripts
├── template.yaml          # SAM infrastructure template
└── .gitignore             # Files to exclude from git
```

## Branching Strategy

### Main Branches
- **`main`** - Production code, always deployable
- **`develop`** - Integration branch for features

### Feature Branches
Create feature branches from `develop`:
```bash
git checkout develop
git checkout -b feature/swipe-gestures
# Make changes
git add .
git commit -m "feat: add swipe gesture support for mobile"
git push origin feature/swipe-gestures
```

### Naming Conventions
- `feature/` - New features (e.g., `feature/batch-api`)
- `fix/` - Bug fixes (e.g., `fix/typo-in-speakers`)
- `hotfix/` - Urgent production fixes (e.g., `hotfix/api-timeout`)
- `chore/` - Maintenance tasks (e.g., `chore/update-dependencies`)

## Commit Message Convention

Follow [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types
- `feat:` - New feature
- `fix:` - Bug fix
- `docs:` - Documentation only
- `style:` - Code style changes (formatting, no logic change)
- `refactor:` - Code refactoring
- `perf:` - Performance improvement
- `test:` - Adding tests
- `chore:` - Maintenance tasks
- `build:` - Build system changes
- `ci:` - CI/CD changes

### Examples
```bash
# Good commits
git commit -m "feat(api): add batch mode support for conferences"
git commit -m "fix(frontend): resolve swipe gesture conflict with scrolling"
git commit -m "perf(lambda): add caching to reduce DynamoDB scans"
git commit -m "docs: add deployment guide for mobile improvements"

# Less ideal (but acceptable)
git commit -m "Add swipe gestures"
git commit -m "Fix bug"  # Too vague - what bug?
```

## Development Workflow

### 1. Start New Feature
```bash
# Update develop branch
git checkout develop
git pull origin develop

# Create feature branch
git checkout -b feature/my-feature

# Make changes
# ... edit files ...

# Stage and commit
git add src/lambda_function.py
git commit -m "feat(api): add new endpoint for X"

# Push to remote
git push origin feature/my-feature
```

### 2. Deploy to Test/Staging
```bash
# Build and test locally
sam build
sam local invoke

# Deploy to staging
sam deploy --config-env staging

# Test the deployment
curl https://staging-api.example.com/quote
```

### 3. Merge to Develop
```bash
# Update feature branch with latest develop
git checkout feature/my-feature
git pull origin develop
git rebase develop  # or merge, depending on preference

# Merge to develop
git checkout develop
git merge feature/my-feature
git push origin develop

# Deploy develop to staging
sam deploy --config-env staging
```

### 4. Release to Production
```bash
# When develop is stable, merge to main
git checkout main
git pull origin main
git merge develop
git tag -a v1.2.0 -m "Release v1.2.0: Add mobile improvements"
git push origin main --tags

# Deploy to production
sam deploy --config-env production
```

## What NOT to Commit

❌ **Never commit these:**
- AWS credentials (`.aws/credentials`, `*.pem`, API keys)
- Environment files with secrets (`.env`, `.env.production`)
- API keys or tokens (Datadog API keys, etc.)
- Personal configuration files
- Build artifacts (`.aws-sam/`, `node_modules/`)
- Large binary files (videos, large images)
- Database dumps with real user data

✅ **Do commit:**
- Source code (`.py`, `.js`, `.html`, `.css`)
- Configuration templates (e.g., `template.yaml`)
- Documentation (`.md` files)
- Tests
- Scripts for deployment/setup
- Example environment files (`.env.example`)

## Pre-commit Checklist

Before committing, ask yourself:

1. ✅ Did I test this code?
2. ✅ Are there any secrets or API keys in my changes?
3. ✅ Is my commit message descriptive?
4. ✅ Did I update relevant documentation?
5. ✅ Are all files properly formatted?

## Git Tips

### View Status
```bash
git status                    # See what's changed
git diff                      # See exact changes
git log --oneline --graph     # Visual commit history
```

### Undo Changes
```bash
git restore <file>            # Discard changes to a file
git reset HEAD~1              # Undo last commit (keep changes)
git reset --hard HEAD~1       # Undo last commit (discard changes)
```

### Stash Work in Progress
```bash
git stash                     # Save work for later
git stash list                # View stashed changes
git stash pop                 # Restore stashed changes
```

### Cherry-pick Commits
```bash
# Apply a specific commit from another branch
git cherry-pick <commit-hash>
```

## Versioning Strategy

Use [Semantic Versioning](https://semver.org/): `MAJOR.MINOR.PATCH`

- **MAJOR** (1.0.0 → 2.0.0): Breaking changes
- **MINOR** (1.0.0 → 1.1.0): New features, backwards compatible
- **PATCH** (1.0.0 → 1.0.1): Bug fixes, backwards compatible

### Creating Releases
```bash
# Tag the release
git tag -a v1.3.0 -m "Release 1.3.0: Mobile improvements"
git push origin v1.3.0

# Create release notes
# List changes since last tag
git log v1.2.0..v1.3.0 --oneline
```

## GitHub Best Practices (if using GitHub)

### Pull Request Template
Create `.github/pull_request_template.md`:

```markdown
## Description
What does this PR do?

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
How was this tested?

## Deployment Notes
Any special deployment steps?

## Screenshots (if applicable)
```

### Branch Protection Rules
For `main` branch:
- ✅ Require pull request reviews
- ✅ Require status checks to pass
- ✅ Prevent force pushes
- ✅ Require linear history

## Recommended Git Configuration

```bash
# Set your identity
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"

# Better diffs
git config --global diff.algorithm histogram

# Reuse recorded conflict resolutions
git config --global rerere.enabled true

# Default branch name
git config --global init.defaultBranch main

# Prettier git log
git config --global alias.lg "log --color --graph --pretty=format:'%Cred%h%Creset -%C(yellow)%d%Creset %s %Cgreen(%cr) %C(bold blue)<%an>%Creset' --abbrev-commit"
```

## Emergency Procedures

### Accidentally Committed Secrets
```bash
# 1. Remove the secret immediately
git rm <file-with-secret>
git commit -m "chore: remove accidentally committed secret"

# 2. Rotate the exposed secret (change password, regenerate API key, etc.)

# 3. For complete removal from history (use with caution):
git filter-branch --force --index-filter \
  "git rm --cached --ignore-unmatch <file-with-secret>" \
  --prune-empty --tag-name-filter cat -- --all

# 4. Force push (dangerous!)
git push origin --force --all
```

### Messed Up a Merge
```bash
# Abort merge in progress
git merge --abort

# Or reset to before merge
git reset --hard ORIG_HEAD
```

## CI/CD Integration (Future)

Consider setting up GitHub Actions or AWS CodePipeline:

```yaml
# .github/workflows/deploy.yml
name: Deploy to Production
on:
  push:
    branches: [main]
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: SAM Deploy
        run: sam deploy --no-confirm-changeset
```

## Questions?

- Confused about when to commit? Commit early, commit often!
- Not sure about branching? Start simple with just `main`
- Made a mistake? Don't panic - git is forgiving!

---

**Remember:** Version control is about collaboration and safety. When in doubt, commit your work and push to a remote backup!
