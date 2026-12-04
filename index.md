---
layout: default
title: Professional Weekly Journal
---
# Professional Weekly Journal

A public-facing record of professional contributions in teaching innovation, AI strategy and faculty development at the University of Illinois Urbana-Champaign.

## Weekly archive

{% assign entries = site.pages | where_exp: "p", "p.path contains 'journal/'" | sort: 'path' | reverse %}
{% for entry in entries %}
- [{{ entry.title }}]({{ entry.url | relative_url }})
{% endfor %}

## Areas of focus

AI fluency and literacy · Faculty development · Teaching and assessment · Learning science · Organizational strategy

*Personal professional record; not an official university publication.*
