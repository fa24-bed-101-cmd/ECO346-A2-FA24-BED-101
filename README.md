# ECO346 Assignment 2: Raahim Ali Imran (FA24-BED-101)

Focus country: Greece. Others: Saudi Arabia, El Salvador, Bangladesh, Nicaragua, Pakistan.

Run: `pip install pandas numpy matplotlib scipy statsmodels`, then `python code/assignment2.py`

## Question 1
World ranks of Greece: I1 = 16, I2 = 14, I3 = 23

![Figure 1](figures/fig1_slopegraph.svg)

**Answer:**

Changing the indicators from I1 to I3 moved our six countries much more, shifting them by 6.0 places on average, while changing the formula from I1 to I2 moved them by only 1.2 places. Saudi Arabia moved the most, dropping 15 places from rank 15 to 30 once women's labour force participation was added. Because the first five indicators are strongly correlated, countries tend to score similarly across them, so switching from an arithmetic mean to a geometric mean barely changes the ranks. Women's labour force participation has almost no correlation with the other indicators, so adding it pulls down countries where fewer women work. A reader should never assume one league table captures true wellbeing, since ranks depend heavily on which indicators are included.

## Question 2
Least correlated indicator: women's labour force participation (lfp_female)

![Figure 2a](figures/fig2a_heatmap.svg)
![Figure 2b](figures/fig2b_profiles.svg)

**Answer:**

Women's labour force participation is least correlated with the other indicators, with rank correlations close to zero. Including it brings genuinely new information into an index instead of repeating the same development signal, though it lowers scores for rich countries with low female employment. Saudi Arabia breaks the heatmap's usual pattern because it scores high on income, health, education, and internet use, yet sits far below the world median on women's labour force participation. In El Salvador's panel, under-5 survival is high and matches the grey median marker, while tertiary enrolment is notably low below the median. Small multiples make comparing indicators inside one country very easy, whereas comparing exact bar lengths across different countries is harder.

## Question 3
Base year: 2007. Average annual growth, 1950-2022: 2.94%

![Figure 3](figures/fig3_greece.svg)

**Answer:**

Panel (b) with the log axis shows Greece's growth more truthfully because equal vertical steps represent equal percentage changes, whereas the linear axis makes early post-war growth look tiny next to later dollar gains. I chose 2007 as the base year because it marks Greece's peak right before the debt crisis, making the subsequent fall easy to see. Choosing an earlier year like 1950 would make the whole chart look like massive long-term growth and hide how far Greece dropped below its peak. In panel (c), Greece in 2022 is still below its 2007 level by roughly 12 percent, sitting around 88. In panel (d), the 5-year centred moving average stops two years early in 2020 because it needs two future years to calculate, while the HP trend continues through 2022 and smooths past the 2020 dip.

## Question 4
Greece's doubling year: 1963. SD of log GDP per capita (six countries): 0.59 in 1950, 0.99 in 2022 (sample SD)

![Figure 4a](figures/fig4a_trajectories.svg)
![Figure 4b](figures/fig4b_event_time.svg)
![Figure 4c](figures/fig4c_sigma.svg)

**Answer:**

Our six countries diverged overall since 1950, as their standard deviation rose from 0.59 to 0.99, matching the wider world's divergence from 0.94 to 1.27 in Figure 4c. However, after peaking around 1977 near 1.21, our six-country spread came back down because Saudi Arabia's income dropped in the 1980s while Bangladesh and Pakistan grew faster later on. Figure 4b lines each country up at its own doubling year, showing what happens right after income doubles, which Figure 4a hides since doubling happened in very different decades. In Figure 4b, Nicaragua falls sharply right after year 0 in 1977, and Saudi Arabia also falls after peaking about 18 years post-doubling. Because we only have six countries, one country's oil shock or civil war swings the whole line, so we cannot treat this small group as proof of global convergence or divergence.
