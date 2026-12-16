# Specification: Ballerina HTTP Library (excerpt used as a test fixture)

_Updated_: 2026/11/30

## Introduction

The key words MUST and MAY are interpreted as in RFC 2119.

## Contents

## 1. Overview

Informative text.

## 11. Client

### 11.4. Feature composition

The features of a client are applied in the following order, from the call outwards to the network. A feature is present only when it is configured.

1. Circuit breaker
2. Redirects
3. Retry
4. Cookies
5. Caching
6. Authentication
7. The connection to the endpoint

Consequences of this order:

- A call and all its retries count as one request for the circuit breaker.
- The request to each redirect location is retried separately.
- Authentication headers are added to each attempt, including retries.
- A response served from the cache is not retried or redirected.

### 11.5. Caching

| Field            | Type            | Default                        | Meaning                                                                                       |
|------------------|-----------------|--------------------------------|-----------------------------------------------------------------------------------------------|
| `enabled`        | `boolean`       | `true`                         | Whether responses are cached.                                                                 |
| `isShared`       | `boolean`       | `false`                        | Whether the cache is a shared cache. A shared cache does not store `private` responses, and honours `s-maxage`. |
| `capacity`       | `int`           | `16`                           | Maximum number of cache entries.                                                              |
| `evictionFactor` | `float`         | `0.2`                          | Fraction of the entries evicted when the cache is full. It MUST be in the range (0, 1].       |
| `policy`         | `CachingPolicy` | `CACHE_CONTROL_AND_VALIDATORS` | Which responses are cached. See rule 2.                                                       |

1. Only responses to `GET` and `HEAD` requests are cached. Requests sent with `submit()` are not cached.
2. With `CACHE_CONTROL_AND_VALIDATORS`, a response is stored only if it has a `Cache-Control` header and an `ETag` or `Last-Modified` header. With `RFC_7234`, this condition does not apply.
3. A response is not stored when it has the `no-store` directive, when the request has the `no-store` directive, or when the cache is shared and the response has the `private` directive. Otherwise, it is stored when it has `max-age`, `s-maxage` with a shared cache, a `Cache-Control` header without `private`, or an `Expires` header, or when its status code is one of `200`, `203`, `204`, `206`, `300`, `301`, `404`, `405`, `410`, `414` and `501`.
4. The cache key is the method and the path of the request. The host and the `Vary` header are not part of the key, so a stored response is reused for a request whose header fields named by `Vary` differ.

## 18. Static code rules

| Id                 | Kind          | Severity | Triggered by                                                                                                                                                               |
|--------------------|---------------|----------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `ballerina/http:1` | VULNERABILITY | MEDIUM   | A resource with the `default` accessor.                                                                                                                                    |
| `ballerina/http:2` | VULNERABILITY | MEDIUM   | A `cors` field whose `allowOrigins` list literal contains `"*"`, in any annotation. Values given through variables or constants are not detected.                          |
| `ballerina/http:3` | VULNERABILITY | HIGH     | A client resource access action with a computed path segment that is a parameter of the enclosing resource, or a field or member access on one.                          |
