# Git Info Troubleshooting Guide

This guide helps troubleshoot why you might see "not-set" in your footer, even though the system is set up to display branch/commit info.

## 1. Verify the Build Script Exports

Run the build script:
```bash
./scripts/build.sh
```

Check the output for these debug lines:
```
DEBUG: GIT_SHA=<value>
DEBUG: GIT_BRANCH=<value>
```

**Interpreting the Results:**
- If you see empty values (e.g., `DEBUG: GIT_SHA=` or `DEBUG: GIT_BRANCH=`), the script didn't detect your Git info
  - Possible cause: You're on a detached HEAD or have no commits
- If you see real values (e.g., `abc123-modified`, `v0.021-branch`), your script is exporting them correctly

## 2. Check Docker Build Output

Run build with verbose logging:
```bash
docker-compose build --progress=plain
```

Look for these lines in the output:
```
=> => ARG GIT_SHA=abc123-modified
=> => ARG GIT_BRANCH=v0.021-branch
=> => ENV APP_VERSION=abc123-modified
=> => ENV APP_BRANCH=v0.021-branch
```

**What to Check:**
- If you see `not-set`, Docker Compose didn't receive values from the environment
- If you see actual values, Docker is correctly embedding them in the image
- Specifically verify `ENV APP_VERSION=abc123` in the logs
  - If it shows `not-set`, Docker isn't seeing `GIT_SHA` or `GIT_BRANCH`

## 3. Inspect the Running Container

After `docker-compose up -d` completes:

### Check Container Logs
```bash
docker-compose logs -f web
```

Look for:
```
Loaded APP_VERSION=abc123, BRANCH_NAME=v0.021-branch
```

If you see `Loaded APP_VERSION=not-set`, the container's environment is missing the values.

### Check Environment Variables
```bash
docker-compose exec web env | grep APP_
```

**Expected Output:**
- Good: `APP_VERSION=abc123` and `APP_BRANCH=v0.021-branch`
- Problem: `APP_VERSION=not-set` (Docker used fallback values)

## 4. Verify Environment Mode

Check Django environment setting:
```bash
docker-compose exec web env | grep DJANGO_ENV
```

**Footer Display Rules:**
- If `DJANGO_ENV=production`: Footer shows "Release: ..."
- If `DJANGO_ENV=development`: Footer shows "Dev Build on branch..."

Verify your `.env.dev` or `.env.prod` matches your intended environment.

## 5. Common Pitfalls

1. **Manual Docker Commands**
   - Running `docker-compose up --build` directly skips the script
   - Result: `GIT_SHA=not-set`

2. **Git State Issues**
   - Detached HEAD: Can't find valid branch/tag
   - Result: Script may show "unknown"

3. **Local Changes**
   - Uncommitted changes add `-modified` suffix
   - Not an error, but indicates "dirty" state

## 6. Debugging Flow

1. Check build.sh output for exported Git variables
2. Verify Docker build logs show correct ARG and ENV values
3. Inspect running container's environment
4. Confirm Django environment setting
5. Address any identified issues

## Resolution Steps

If you find "not-set" in your footer:
1. Start with `./scripts/build.sh` and check debug output
2. Follow each step in this guide until you identify where the values are lost
3. Fix the identified issue
4. Rebuild using the script (not direct docker commands)

The footer should now show the correct branch/tag and commit hash instead of "not-set".
