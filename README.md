# GAID Observatory

The GAID Observatory is a website that presents data on artificial intelligence (AI) from the Global AI Dataset (GAID). The website has 87 charts in 22 topics and 248 country pages. The GAID Observatory is created and maintained by Jason Hung.

The website will open at https://observatory.aiinsocietyhub.com and is not live yet. Pages that carry a note marked “Draft” are still being written.

## Data

All data come from GAID wave 2, version 1, on Harvard Dataverse: https://doi.org/10.7910/DVN/CO99MB

## Folders

- `site`: the finished website, with its pages, charts, images, data files and search index
- `code`: the scripts that build the data and the pages
- `registry`: the list of indicators, chart texts, source summaries and image credits
- `methodology`: how the indicators were selected
- `design`: notes on the data build and the chart colours
- `notes`: working images and lists

## Build

Download and unzip `gaid_w2_v1.zip` from Harvard Dataverse, then run these commands in this order.

```
python3 -P code/build_data.py <unzipped gaid_w2_v1 folder>
python3 -P code/build_site.py <unzipped gaid_w2_v1 folder>
npx -y pagefind@1 --site site
node code/preview_images.mjs
python3 -P code/serve.py
```

The last command shows the website at http://localhost:8080. The build needs Python with pandas, pyarrow, markdown and openpyxl. The link preview images need Google Chrome and Node 22 or later.

## Licence

The MIT licence covers the code. The data keep the licences of their original sources, which are shown under each chart. Libraries by other authors keep their own licences.
