---
title: "后量子 TLS 的网络侧识别"
category: "TLS"
tags: ["TLS", "PQC", "QUIC"]
date: 2026-12-10
status: draft
---

# 后量子 TLS 的网络侧识别

## 核心原理

TLS ClientHello 中的 supported_groups 和 key_share 可提供协商能力线索，但不能单独证明客户端持有有效密钥或完成握手。

## 工程设计与验证

结合握手完成率、报文大小及服务端资源指标比较不同协商组的开销。ECH 等机制可能限制网络侧可见性。

## 研究状态

本文为初始研究笔记，尚未进行独立实验验证或正式查新。
