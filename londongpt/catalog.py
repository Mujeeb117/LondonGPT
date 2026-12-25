CATEGORIES = {
 'housing': ('Housing & property','Compare median property prices in Greenwich and Newham','property house housing flat rent sale prices valuation mortgage'),
 'transport': ('Public transport','Which Tube lines have disruptions?','tube train transport underground elizabeth railway dlr disruption commute'),
 'cycling': ('Cycling & mobility','Where are bikes available near Westminster?','bike bikes bicycle bicycles cycling dock docks santander'),
 'air': ('Air quality','Forecast PM2.5 in Westminster tomorrow','air pollution pm2.5 pm10 nitrogen dioxide no2'),
 'weather': ('Weather & climate','Will it rain in Camden tomorrow?','weather rain temperature climate wind forecast rainfall'),
 'crime': ('Reported crime','Show reported crime categories near Stratford','crime theft burglary robbery police safety'),
 'food': ('Food hygiene','Show food hygiene ratings in Camden','hygiene food restaurant rating inspection'),
 'business': ('Food business landscape','What types of food businesses operate in Westminster?','business businesses coffee cafe café competition retail'),
 'energy': ('Energy & carbon','What is London’s electricity carbon intensity?','energy electricity carbon intensity grid emissions'),
 'jobs': ('Jobs & skills','Find data scientist jobs in London','job jobs salary hiring vacancy vacancies skills employment career'),
 'population': ('Population & demographics','Compare population in Camden and Newham','population demographics residents census density'),
 'fire': ('Fire & emergency research','Compare historical fire response times in London','fire brigade emergency response incident'),
 'knowledge': ('Research & methodology','What are the limitations of LondonGPT data?','methodology limitations sources report documentation privacy how works')
}
# Approximate representative points, not borough boundaries or exact user locations.
PLACES = {
 'Barking and Dagenham':(51.560,0.155),'Barnet':(51.625,-0.151),'Bexley':(51.454,0.150),'Brent':(51.558,-0.281),'Bromley':(51.403,0.019),'Camden':(51.541,-0.143),'City of London':(51.515,-0.092),'Croydon':(51.373,-0.098),'Ealing':(51.513,-0.306),'Enfield':(51.653,-0.079),'Greenwich':(51.482,0.005),'Hackney':(51.545,-0.055),'Hammersmith and Fulham':(51.492,-0.222),'Haringey':(51.590,-0.111),'Harrow':(51.580,-0.341),'Havering':(51.577,0.213),'Hillingdon':(51.544,-0.477),'Hounslow':(51.468,-0.361),'Islington':(51.538,-0.103),'Kensington and Chelsea':(51.499,-0.194),'Kingston upon Thames':(51.409,-0.306),'Lambeth':(51.457,-0.123),'Lewisham':(51.445,-0.020),'Merton':(51.410,-0.191),'Newham':(51.529,0.032),'Redbridge':(51.559,0.074),'Richmond upon Thames':(51.461,-0.303),'Southwark':(51.503,-0.087),'Sutton':(51.361,-0.194),'Tower Hamlets':(51.520,-0.040),'Waltham Forest':(51.591,-0.013),'Wandsworth':(51.457,-0.192),'Westminster':(51.500,-0.125)}
AREAS={'Stratford':('Newham',51.542,0.004),'Canary Wharf':('Tower Hamlets',51.505,-0.020),'Woolwich':('Greenwich',51.491,0.070),'Brixton':('Lambeth',51.462,-0.115),'Ilford':('Redbridge',51.558,0.071),'London Bridge':('Southwark',51.505,-0.087),'King’s Cross':('Camden',51.530,-0.123),'Barking':('Barking and Dagenham',51.539,0.081)}
SOURCES={
 'housing':('HM Land Registry Price Paid Data','https://www.gov.uk/government/statistical-data-sets/price-paid-data-yearly-file'),
 'transport':('Transport for London Unified API','https://api.tfl.gov.uk/'),
 'cycling':('Transport for London BikePoint API','https://api.tfl.gov.uk/'),
 'air':('Open-Meteo / CAMS modelled air quality','https://open-meteo.com/en/docs/air-quality-api'),
 'weather':('Open-Meteo weather forecast','https://open-meteo.com/en/docs'),
 'crime':('Police.uk street-level data','https://data.police.uk/docs/method/crime-street/'),
 'food':('Food Standards Agency FHRS','https://ratings.food.gov.uk/'),
 'business':('Food Standards Agency FHRS','https://ratings.food.gov.uk/'),
 'energy':('NESO Carbon Intensity API','https://carbonintensity.org.uk/'),
 'jobs':('Adzuna UK job advertisements','https://developer.adzuna.com/docs/search'),
 'population':('ONS population estimates (user import)','https://www.ons.gov.uk/peoplepopulationandcommunity/populationandmigration/populationestimates'),
 'fire':('London Fire Brigade mobilisation records (user import)','https://data.london.gov.uk/'),
 'knowledge':('LondonGPT methodology','/docs/methodology')}
