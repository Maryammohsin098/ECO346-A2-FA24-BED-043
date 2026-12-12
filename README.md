# ECO346 Assignment 2 (Fall 2026), FA24-BED-043
Name: Maryam Mohsin
Roll Number: FA24-BED-043

Focus country: **Netherlands (NLD)**. Others: Guatemala, Indonesia, Portugal, India, and Pakistan (benchmark).

Language: Python. Data are read directly from the course repository.
To reproduce: `pip install -r requirements.txt`, then `python code/assignment2.py`.

## Question 1: Ranking the world three ways

| Netherlands world rank | I1 | I2 | I3 |
|---|---|---|---|
| out of 137 | 9 | 9 | 6 |

![Figure 1](figures/fig1_slopegraph.svg)

**Answer (about 120 words):**

Changing formulas (I1 -> I2) from arithmetic mean to geometric mean did not have much effect on the overall rankings. However, change in indicators (I1 -> I3) led to significant effects as it moved from 5 scores to 6 scores. Moreover, the original 5 scores were highly correlated but with the 6th score of Women's participation rate, which was uncorrelated, it gave us new information about the ranks of each country. Therefore, changing how we average the countries did not show much change, but adding a new score moved them more because it tells us something the other five don't.
One major caveat is about choosing which index score to include and which to exclude. For example Pakistan's rank falling from 116 to 128 when adding Women's participation. It can severely impact the results which is why we should not treat one league table as the true rankings of countries.

## Question 2: How the indicators move together

![Figure 2a](figures/fig2a_heatmap.svg)
![Figure 2b](figures/fig2b_profiles.svg)

Least correlated indicator: women's labour force participation (`lfp_female`).

**Answer (about 120 words):**

The Spearman correlation ranks, so it handles curved one-directional relationships and resists outliers. The heatmap places similar indicators together using hierarchical clustering. The map uses gradients of red and blue to place each indicator's ranks accordingly, among which the least correlated indicator resulted to be Female labor force participation. But the country Portugal departs from the as it is at about the 87th percentile for life expectancy but only the 58th for internet use, although the two correlate strongly (0.81).
I used small multiples because each country's shape is easy to read, but comparing two countries on one indicator is challenging.
## Question 3: One country, four views

![Figure 3](figures/fig3_four_views.svg)

Base year: 1973. Average annual growth of GDP per capita, 1950-2022: 2.29%.

**Answer (about 150 words):**

The difference between linear and log axis is the slope change. In a log axis equal slope means equal growth. But in linear axis, it makes recent growths look much larger. Linear graphs show how much was added but log axis shows how fast it grew. Hence log axis is preferred because lessens the exaggeration in linear axis and also helps see the full picture.
I chose 1973, the year of the first oil shock, as the end of the post war era. Changing it rescales the index but not its shape, with 1950 = 100, 2022 reads about 520 instead of 238. Moreover, index sets 1973 as 100, so 238 in 2022 means income is about 2.4 times the 1973 level.
From the graph we see that the centered 5-year average needs two future years, so it stops at 2020 instead of 2022. HP reaches 2022 but is less reliable at the end of a sample. But the HP smooths out bumps and draws a clean trend line.


## Question 4: Trajectories and convergence

![Figure 4a](figures/fig4a_spaghetti.svg)
![Figure 4b](figures/fig4b_event_time.svg)
![Figure 4c](figures/fig4c_sigma.svg)

Doubling year of the Netherlands: 1971. Standard deviation of log GDP per capita (six countries): 0.90 in 1950, 0.86 in 2022.

**Answer (about 150 words):**

Spread means that how far apart country's incomes are. The standard deviation among the six countries shrinked leading to a convergence, in the world it diverged by moving from 0.94 to 1.27.
The event time graph lines up countries at the same milestone to judge how each country grew after it.
The doubling year range from 1967 to 2011 and it is when a country first became twice as rich as it was in 1950. Lining countries up at that year shows who grew fastest after reaching the same milestone.
The caveat is that the countries chosen are not random sample. Each country holds great weight and can change the spread a lot. 
