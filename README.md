# Rent Radar

## Problem
House hunting in Australia means constantly refreshing rental portals, manually copying listings into spreadsheets, and emailing agents individually to arrange inspections. Good properties get taken quickly, so finding and contacting agents early makes a big difference.

## What it does
Rent Radar is a personal rental assistant with three main functions:

- **Find:** Automatically checks listing sources every 4 hours for properties matching your criteria, including suburbs, price, bedrooms, bathrooms, parking, and pets.
- **Track:** Records new listings in Google Sheets, assigns scores, and prevents duplicate entries.
- **Act:** Drafts inspection enquiry emails for your approval, sends approved requests, and adds confirmed inspections to Google Calendar.

## Architecture

![Rent Radar Architecture](architecture.webp)

## Status
Week 2: pipeline filters listings and saves them to Google Sheets without duplicates (tested with pytest). Listing source: portal email alerts via the Gmail API, since Domain's API is limited to businesses.
