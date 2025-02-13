# Deployment Notes

## AWS Lightsail Container Deployment

### Push Docker Image to Lightsail
The following command successfully pushes the Docker image to AWS Lightsail container service:

```bash
DOCKER_HOST=unix:///Users/go/.docker/run/docker.sock aws lightsail push-container-image \
  --region us-east-1 \
  --service-name blue-sky-online-real-estate-school-web-site-production \
  --label blue-sky-real-estate-latest \
  --image blue-sky-real-estate:latest
```

### Latest Successful Deployment
- Date: January 1, 2024
- Image Reference: `:blue-sky-online-real-estate-school-web-site-production.blue-sky-real-estate-latest.1`

### Notes
- Make sure Docker Desktop is running before executing the push command
- The DOCKER_HOST environment variable is required to properly connect to Docker on macOS
- The image will be available in Lightsail using the reference name provided in the command output
