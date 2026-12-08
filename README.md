Capital One Job Tracker
A small Python script that lists Capital One job openings newest first.
The Capital One careers site doesn't let you sort search results by date. Every individual job page does show a "Posted MM/DD/YYYY" date, so this script collects the listings for a search, reads each posting date, and sorts them from most recent to oldest.
What it does
Runs a keyword search on capitalonecareers.com and collects every job link across the result pages.
Opens each job page and reads the posting date, requisition ID, title, and location.
Sorts the jobs by posting date, newest first.
Prints the results in the terminal and saves them to a CSV file you can open in Excel.
Requirements
Python 3.8 or newer
`requests` and `beautifulsoup4`
```
pip install requests beautifulsoup4
```
Usage
```
python capital_one_latest_jobs.py "data analyst"
```
Options
Option	Description	Example
`--days N`	Only show jobs posted in the last N days	`--days 14`
`--location TEXT`	Only keep jobs whose location contains this text	`--location "Remote"`
`--max-pages N`	Maximum number of search result pages to scan (default 10)	`--max-pages 5`
`--out FILE`	Name of the CSV file to save (default `capital_one_jobs.csv`)	`--out analyst_jobs.csv`
Examples
```
python capital_one_latest_jobs.py "data scientist" --days 30
python capital_one_latest_jobs.py "business analyst" --location "Texas"
python capital_one_latest_jobs.py "data analyst" --max-pages 3 --out latest.csv
```
On a Mac, use `python3` instead of `python`.
Output
Each result shows the posting date, requisition ID, job title, location, and a link to the posting. The CSV contains these columns:
`posted`, `req_id`, `title`, `location`, `url`
Jobs where no posting date could be found are listed at the bottom.
Notes
The script only reads publicly visible job pages. It does not log in or access anything private.
It pauses between requests to avoid overloading the website. Please don't run it repeatedly in quick succession.
It depends on how the careers site is currently laid out. If Capital One changes the page structure, parts of the script (such as title or date extraction) may need updating.
Always confirm the details on the official Capital One careers site before applying.
Disclaimer
This is an independent personal project and is not affiliated with or endorsed by Capital One.
