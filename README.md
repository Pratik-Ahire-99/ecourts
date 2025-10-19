# Delhi eCourts Daily Cause List Scraper

A Python script to fetch daily court listings from the [Delhi District Courts](https://newdelhi.dcourts.gov.in/cause-list-%e2%81%84-daily-board/) website.

---

## Features

- Input case details: **CNR** or **Case Type, Number, Year**.  
- Automatically check for **today** or **tomorrow**'s daily board.  
- Display **Serial Number, Court Name, CNR, and Case Details**.  
- Optionally **download case PDFs** (if available).  
- Optionally **download the entire cause list** for a selected date.  
- Save results as **JSON files** for easy access.

---

## Requirements

- Python 3.8+  
- Google Chrome (latest version)  
- Packages listed in `requirements.txt`:

```bash
pip install -r requirements.txt
