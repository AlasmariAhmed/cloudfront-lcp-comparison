# EC2 vs S3 vs CloudFront: Does Hosting Change Page Speed?

An AWS Cloud Quest lab. I served the same static site four ways and measured Largest Contentful Paint (LCP) in Chrome DevTools.

![Architecture](diagrams/architecture.png)

## Setups

1. **EC2:** Flask app on one instance (`us-east-1`)
2. **S3:** static website hosting (`us-east-1`)
3. **CloudFront → S3:** edge location in Jeddah, S3 as the origin
4. **CloudFront → EC2:** edge location, EC2 as the origin

## Results

| Setup | LCP | LCP element |
|-------|-----|-------------|
| EC2 | 1.10 s | Page title |
| S3 | 1.14 s | Page title |
| CloudFront → EC2 | 1.46 s | Page title |
| CloudFront → S3 (run 1) | 0.25 s | Background image |
| CloudFront → S3 (run 2) | 1.04 s | Background image |

Chrome DevTools, cache disabled, no throttling.

| EC2: 1.10 s | S3: 1.14 s |
|---|---|
| ![EC2 LCP](screenshots/01-ec2-lcp.png) | ![S3 LCP](screenshots/02-s3-lcp.png) |

Moving the site from a server to S3 made no difference.

## What I learned

**1. One run isn't enough.** The same CloudFront setup gave 0.25 s once and 1.04 s the next time. My first conclusion, "CloudFront is 4× faster", came from a lucky single run.

| CloudFront → S3, run 1: 0.25 s | CloudFront → S3, run 2: 1.04 s |
|---|---|
| ![CloudFront run 1](screenshots/03-cloudfront-lcp.png) | ![CloudFront run 2](screenshots/08-cloudfront-s3-lcp-rerun.png) |

**2. Chrome doesn't always measure the same element.** In a wide window the background image fills the screen, and Chrome ignores full-screen background images for LCP, so it measures the title. In a narrow window (note the collapsed "Menu" button) it measures the image. Comparing the two isn't fair.

| Wide layout: LCP = page title | Narrow layout: LCP = background image |
|---|---|
| ![Wide layout](screenshots/06-cloudfront-ec2-lcp.png) | ![Narrow layout](screenshots/08-cloudfront-s3-lcp-rerun.png) |

**3. CloudFront worked, but the page still waited on other servers.** The response headers confirm the page came from the Jeddah edge cache (`X-Amz-Cf-Pop: JED50-P6`, `X-Cache: Hit from cloudfront`), yet LCP was still about 1 s. The request list shows why: the page also loads fonts and scripts from Google Fonts, Font Awesome, cdnjs and jsDelivr. The title waits on a Google font, loaded without `display=swap`, and on the render-blocking Font Awesome script (`all.js`).

![CloudFront response headers](screenshots/07-cloudfront-s3-network.png)

**Takeaway:** check what the LCP element is waiting on before changing infrastructure. Here, a two-line HTML fix would likely help more than any hosting change.

## Limitations

- Mostly one run per setup, and window size wasn't kept the same
- The S3 bucket is public (needed for the website endpoint)
- EC2 ran Flask's development server, not a production setup

## Next steps

- Re-test with 5 runs per setup at a fixed window size
- Add `&display=swap` to the font URL and `defer` to the Font Awesome script
- Make the bucket private with Origin Access Control (OAC)
- Rebuild it in Terraform

## Repo

```
app/          Flask version (EC2)
site/         Static version (S3 / CloudFront)
diagrams/     Architecture (draw.io + PNG)
screenshots/  DevTools measurements
```

Template: [Start Bootstrap Grayscale](https://startbootstrap.com/theme/grayscale) (MIT)
