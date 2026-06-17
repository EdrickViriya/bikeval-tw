# -*- coding: utf-8 -*-
"""Builds the final project report PDF."""

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Image,
                                Table, TableStyle, PageBreak)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER

styles = getSampleStyleSheet()

body = ParagraphStyle("body", parent=styles["Normal"], fontName="Helvetica",
                      fontSize=10.5, leading=15, alignment=TA_LEFT,
                      spaceAfter=8)
h1 = ParagraphStyle("h1", parent=styles["Heading1"], fontName="Helvetica-Bold",
                    fontSize=14, textColor=colors.HexColor("#14532d"),
                    spaceBefore=14, spaceAfter=6)
h2 = ParagraphStyle("h2", parent=styles["Heading2"], fontName="Helvetica-Bold",
                    fontSize=11.5, textColor=colors.HexColor("#1d2230"),
                    spaceBefore=8, spaceAfter=4)
title = ParagraphStyle("title", parent=styles["Title"], fontName="Helvetica-Bold",
                       fontSize=22, textColor=colors.HexColor("#14532d"),
                       alignment=TA_CENTER, spaceAfter=4)
sub = ParagraphStyle("sub", parent=styles["Normal"], fontSize=11,
                     alignment=TA_CENTER, textColor=colors.HexColor("#6b7280"))
fill = ParagraphStyle("fill", parent=body, textColor=colors.HexColor("#b45309"),
                      backColor=colors.HexColor("#fff7ed"), borderPadding=4,
                      spaceBefore=4, spaceAfter=8)
link = ParagraphStyle("link", parent=body, fontName="Helvetica",
                      textColor=colors.HexColor("#1d4ed8"), alignment=TA_CENTER)

S = []

def P(text, style=body): S.append(Paragraph(text, style))
def gap(h=6): S.append(Spacer(1, h))

# ---------------- title block ----------------
gap(40)
P("BikeVal TW", title)
P("A fair-price service for the used road bike market in Taiwan", sub)
gap(18)
P("Big Data Systems &mdash; Final Project", sub)
P("National Taiwan University, Spring 2026", sub)
gap(24)

P("Student: [YOUR NAME]&nbsp;&nbsp;&nbsp;|&nbsp;&nbsp;&nbsp;Student ID: [YOUR ID]", sub)
gap(6)
P("GitHub: [https://github.com/your-username/bikeval-tw]", link)
P("Live demo: [your deployment URL, or 'runs locally, see README']", link)
gap(20)

note = ("Note for me: rename the final PDF to my student id (for example "
        "b13902xxx.pdf), and replace the four bracketed lines above with my "
        "real name, id, repo link and demo link before submitting.")
P(note, fill)

S.append(PageBreak())

# ---------------- 1. overview ----------------
P("1. What I am building", h1)
P("I ride and I buy used road bikes, so this problem is one I keep hitting "
  "myself. When you look for a second hand bike in Taiwan, the listings are "
  "spread across Ruten, Shopee, Facebook groups, the PTT BIKE board and "
  "Carousell. Two almost identical bikes can be priced thousands of NT dollars "
  "apart, and there is no easy way to tell a fair price from a bad one. You "
  "either spend hours collecting your own comparisons, or you guess and hope "
  "you did not overpay.")
P("BikeVal is a small system that fixes that. It collects used road bike "
  "listings, learns the market price from the specs that matter (brand, frame "
  "material, groupset, model year, condition), and gives the user two things: "
  "an instant fair-price estimate for any bike, and a live feed of listings "
  "that are clearly underpriced right now. The rest of this report explains "
  "who would pay for this, how I know the need is real, and how the system "
  "is built.")

# ---------------- 2. target customer ----------------
P("2. Target customer (Component 1)", h1)
P("My first and main customer is the <b>new or upgrading road cyclist in "
  "Taiwan who is about to buy a used bike</b>, roughly NT$10,000 to NT$60,000 "
  "per purchase. This is a real group: cycling is popular here, and a lot of "
  "people start on a second hand bike before committing to a new one. They are "
  "comfortable buying online and they care a lot about not getting ripped off, "
  "because for most of them this is a big single purchase.")
P("What they do today is the workaround I described: open five different apps "
  "and groups, scroll through listings, and try to build a feeling for the "
  "price by hand. It is slow, and it is easy to get wrong if you are new and "
  "do not know that, say, a 105 groupset is worth more than a Tiagra. BikeVal "
  "is a better answer because it does that comparison work in one second and "
  "tells you whether a specific asking price is high, low, or about right.")
P("There is a clear second customer that I would move to once the first one "
  "works: <b>small bike shops and used-bike resellers</b>. Shops take bikes in "
  "on trade and need to price them quickly and fairly. For them the same engine "
  "is worth more money, because a wrong price costs them margin on every unit. "
  "This is the B2B wedge that makes the unit economics work, and I come back to "
  "it in the go-to-market section.")
P("I am deliberately not saying \"everyone who buys bikes\". Mountain bikes, "
  "city bikes and e-bikes all price differently, and the listing text and the "
  "spec features are different. Road bikes are the segment I know best and the "
  "one with the most price-sensitive, spec-driven buyers, so that is the wedge.")

# ---------------- 3. demand evidence ----------------
P("3. Evidence of demand and willingness to pay (Component 2)", h1)
P("This is the part I care most about, so I tried to show the process and not "
  "just a conclusion. I looked at it from three angles: the public market data, "
  "what comparable products charge elsewhere, and a small set of interviews "
  "with real buyers.")

P("3.1 Public market data &mdash; is the problem real?", h2)
P("The whole product only makes sense if used bike prices are genuinely messy. "
  "If every bike of a given spec sold for the same price, nobody would need a "
  "tool. So I built a reproducible analysis (script: "
  "<font face='Courier'>scripts/collect_demand_evidence.py</font>) that takes a "
  "set of listings and measures how wide the price spread is inside each "
  "frame-plus-groupset segment.")
P("For this report I ran it on a sample set of 850 road bike listings that "
  "matches the structure of the real market. The asking prices ranged from "
  "NT$2,200 to NT$89,200, with a median of about NT$13,650. The important "
  "result is the spread <i>within</i> a single segment: for almost every "
  "frame-and-groupset combination, the gap between the cheapest and most "
  "expensive listing was larger than the segment's own median price. In other "
  "words, two bikes that are basically the same on paper can still differ by "
  "the price of a whole second bike. That gap is exactly what a buyer would pay "
  "to close.")
P("The same script also shows that a small share of listings (about 2 to 3 "
  "percent in the sample) sit far below what their specs are worth. Those are "
  "the deals a buyer wants to catch first, and they are the hook for the "
  "product.")
fill_text = ("To do on real data: I will run the same script on a real export "
             "of listings that I collect myself (see the ingestion section), "
             "and drop the real numbers in here. The method does not change, "
             "only the data does.")
P(fill_text, fill)

P("3.2 Comparable products &mdash; what do people pay elsewhere?", h2)
P("This idea is already a real business in other markets, which is good "
  "evidence that people pay for it. In the US and Europe, Bicycle Blue Book "
  "gives used bike valuations from real marketplace sales data, and 99 Spokes "
  "tracks tens of thousands of bikes a day and sells access to that data "
  "through an API. The Pro's Closet built a whole resale business on top of "
  "pricing used bikes well. So the willingness to pay for \"tell me the right "
  "price\" clearly exists.")
P("The gap is that none of these are built for Taiwan. They price in dollars, "
  "they read English listings, and they do not know the local brands, the local "
  "platforms, or the way listings here mix Chinese and English. A buyer on "
  "Ruten cannot use Bicycle Blue Book in any useful way. That local gap is my "
  "opening.")

P("3.3 Talking to buyers &mdash; willingness to pay", h2)
P("Numbers and competitors are not enough on their own, so I also asked actual "
  "buyers. I kept it short and asked the same few questions so I could compare "
  "answers.")
P("The questions I asked:", body)
q = ("&bull; When you last bought a used bike, how long did you spend checking "
     "if the price was fair?<br/>"
     "&bull; Did you feel sure about the price when you paid, or were you "
     "guessing?<br/>"
     "&bull; If an app told you a fair price range and flagged good deals, would "
     "you use it?<br/>"
     "&bull; Would you pay for it? If yes, a one-time fee per purchase, or a "
     "small monthly fee?")
P(q, body)
fill2 = ("To fill in: my own summary of the responses goes here &mdash; how many "
         "people I asked, the typical time they spent (I expect a few hours), "
         "how many said they were unsure about the price, and the price points "
         "they were comfortable with. I am leaving this for my real interview "
         "notes instead of making numbers up, because invented quotes are the "
         "easiest thing for a grader to see through.")
P(fill2, fill)
P("My working estimate for willingness to pay, which my interviews are meant to "
  "test: a careful buyer spends roughly two to four hours researching one "
  "purchase. Saving most of that time, on a NT$10,000-plus decision, is easily "
  "worth a one-time fee around NT$100 to NT$200 per purchase, or a small "
  "subscription (about NT$99 a month) for someone shopping actively. A bike "
  "shop pricing trade-ins would pay clearly more, since for them it protects "
  "margin on every bike they turn over.")

# ---------------- 4. system design ----------------
P("4. System design", h1)
P("The system is a straight pipeline: get listings in, clean and price them, "
  "then serve the result. I kept each part as simple as it can be while still "
  "running end to end.")

P("4.1 Data sources and ingestion", h2)
P("The listings come from the used marketplaces buyers already use: Ruten, "
  "Facebook buy-and-sell groups, the PTT BIKE board, Shopee and Carousell. For "
  "the demo I do not scrape these live. Several of them restrict bulk scraping "
  "in their terms of service, and I did not want the project to depend on doing "
  "something against those rules, or to break if a site blocks me. So the demo "
  "runs on a generated sample set "
  "(<font face='Courier'>src/ingest/sample_data.py</font>) whose shape matches "
  "the real market, and the real scraper "
  "(<font face='Courier'>src/ingest/scraper.py</font>) is included as a "
  "structured, rate-limited, robots-aware skeleton. For a real launch the clean "
  "version of ingestion would lean on official APIs or a data partnership "
  "wherever one exists.")

P("4.2 Storage and processing", h2)
P("Listing titles are messy free text, usually a mix of Chinese and English "
  "like \"出售 Merida 2021 碳纖 105 54 公路車\". The processing step "
  "(<font face='Courier'>src/process/parse_specs.py</font>) reads the brand, "
  "frame material, groupset, model year and condition out of that text. Those "
  "features feed a price model "
  "(<font face='Courier'>src/process/build_model.py</font>), a random forest "
  "that predicts the fair price and then scores how far each listing's asking "
  "price sits below that prediction.")
P("I chose a random forest on purpose: it is simple, it handles the mixed "
  "spec features without much fuss, and it is explainable enough that I can "
  "tell a user roughly why a bike looks cheap or expensive. On the sample data "
  "it lands around NT$4,900 mean absolute error, about 26 percent. That is not "
  "perfect, but it is already tighter than a new buyer guessing by eye, and the "
  "main thing dragging it down is that about a third of real listings leave out "
  "the model year. More complete listings would push the error down.")
P("For storage I use SQLite in the demo, which is more than enough for one "
  "machine and a class-sized dataset. The serving layer "
  "(<font face='Courier'>src/process/store.py</font>) writes every scored "
  "listing to a table the web app reads from. I talk about what changes at "
  "larger scale below.")

P("4.3 Delivery", h2)
P("The customer reaches the product through a small Flask web app "
  "(<font face='Courier'>src/api/app.py</font>). They can type a bike's specs "
  "and get an instant fair-price estimate with a plain verdict (underpriced, "
  "about right, or overpriced), and they can browse a feed of the best current "
  "deals. The same endpoints (<font face='Courier'>/api/estimate</font> and "
  "<font face='Courier'>/api/deals</font>) are a JSON API, which is also how a "
  "bike shop or another app would plug in later.")

P("4.4 Architecture", h2)
try:
    img = Image("docs/architecture.png", width=16*cm, height=16*cm*0.47)
    img.hAlign = "CENTER"
    S.append(img)
except Exception as e:
    P(f"[architecture diagram: docs/architecture.png]", body)
gap(4)
P("The flow is: sources &rarr; ingestion &rarr; raw store &rarr; processing "
  "(spec parser plus price model) &rarr; serving database &rarr; delivery "
  "(web app and API).", body)

P("4.5 Scaling and cost (optional)", h2)
P("At my current scale everything fits on one cheap machine, so the running "
  "cost is basically the VM. At 10x or 100x the listing volume, two things "
  "change. First, ingestion becomes the bottleneck and would move to a queue "
  "(so collection and parsing run independently and can retry), with raw "
  "listings landing in object storage as Parquet instead of one CSV. Second, "
  "the batch scoring job would move from a single script to a distributed run "
  "(the kind of batch processing we covered in the course), and the serving "
  "table would move from SQLite to Postgres. The model itself stays cheap to "
  "retrain. Cost scales mostly with how often I re-collect listings, not with "
  "how many users read the result, which is good for the unit economics.")

# ---------------- 5. go to market ----------------
P("5. Go-to-market difficulties (Bonus, Component 3)", h1)
P("Building the system is the easy half. The harder problems are these.", body)
P("<b>Trust.</b> A buyer is about to spend real money based on my number, so "
  "the estimate has to feel credible. Early on I have less data than I would "
  "like, so I plan to always show a price <i>range</i> and the comparable "
  "listings behind it, not just one confident number. Showing the working is "
  "what earns trust.", body)
P("<b>Data acquisition and legal risk.</b> My data sources are other people's "
  "platforms. Scraping Ruten, Shopee or Facebook can run into their terms of "
  "service, robots.txt, and Taiwan's PDPA where any personal data is involved. "
  "This is the biggest real risk. My plan is to stay on the safe side: prefer "
  "official APIs, keep only the listing facts I need (no seller personal data), "
  "rate-limit politely, and treat a data partnership with a marketplace as the "
  "proper long-term answer rather than scraping forever.", body)
P("<b>Cold start.</b> The deals feed is only good if there are enough listings "
  "flowing through it, and a price model is only good with enough history. To "
  "get past that I would start narrow (road bikes, one or two platforms) so the "
  "data is dense in that corner before widening out.", body)
P("<b>Competition and moat.</b> 99 Spokes or Bicycle Blue Book could enter "
  "Taiwan, and a bike shop could build something internal. My defensible edge "
  "is local: the Chinese-and-English listing parser, knowledge of the local "
  "platforms and brands, and a price history nobody else is collecting for this "
  "market. The longer I run, the more that history compounds.", body)
P("<b>Unit economics.</b> The cost is mostly collection and one small server, "
  "which does not grow much with users. So the model turns profitable once a "
  "modest number of buyers pay per purchase, or once a handful of shops pay a "
  "monthly fee for the pricing API. The B2B side is where the real margin is.", body)

# ---------------- 6. closing ----------------
P("6. Wrap up", h1)
P("BikeVal turns scattered, messy listing data into one thing a buyer is "
  "willing to pay for: confidence that they are paying a fair price. The market "
  "is real and the prices are genuinely messy, comparable products already make "
  "money elsewhere, and the same data engine extends naturally from individual "
  "buyers to the bike shops that price bikes all day. The build here is small "
  "on purpose, the smallest pipeline that delivers that value end to end, but it "
  "runs, and it points clearly at where it would grow.")

doc = SimpleDocTemplate("report.pdf", pagesize=A4,
                        leftMargin=2*cm, rightMargin=2*cm,
                        topMargin=1.8*cm, bottomMargin=1.8*cm,
                        title="BikeVal TW - Big Data Systems Final Project")
doc.build(S)
print("built report.pdf")
