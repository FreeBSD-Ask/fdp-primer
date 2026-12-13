# A.1.AsciiDoctor 书籍

这些示例并不详尽——它们没有包含所有可能希望使用的元素，尤其是在文档的 Front Matter 中。要查看更多 AsciiDoctor 示例，请查看本文件以及 Git **doc** 存储库中其他文档的 AsciiDoc 源，或从 <https://cgit.freebsd.org/doc/> 开始在线查看。

**示例：AsciiDoctor 书籍**

```asciidoc
---
title: An Example Book
authors:
  - author: The FreeBSD Documentation Project
copyright: 1995-2026 The FreeBSD Documentation Project
releaseinfo: "" 
trademarks: ["general"] 
---

= An Example Book
:doctype: book
:toc: macro
:toclevels: 2
:icons: font
:xrefstyle: basic
:relfileprefix: ../
:outfilesuffix:
:sectnums:
:partnums:
:chapter-signifier: Chapter
:part-signifier: Part
:source-highlighter: rouge
:experimental:
:skip-front-matter:
:book: true
:pdf: false

ifeval::["{backend}" == "html5"]
:chapters-path: content/en/books/bookname/
endif::[]

ifeval::["{backend}" == "pdf"]
:chapters-path:
endif::[]

ifeval::["{backend}" == "epub3"]
:chapters-path:
endif::[]

[abstract]
Abstract

Abstract section

'''

toc::[]

:sectnums!:

\include::{chapters-path}preface/_index.adoc[leveloffset=+1]

:sectnums:

\include::{chapters-path}parti.adoc[lines=7..18]

\include::{chapters-path}chapter-name/_index.adoc[leveloffset=+1]
```
