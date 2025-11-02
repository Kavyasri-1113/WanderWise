
import os
import pandas as pd
from sklearn.cluster import KMeans
import matplotlib.pyplot as plt
import seaborn as sns

sns.set(style="whitegrid") 


folder_name = "data"
if not os.path.exists(folder_name):
    os.makedirs(folder_name)
    print(f"Folder '{folder_name}' created!")
else:
    print(f"Folder '{folder_name}' already exists.")

spots = pd.DataFrame({
    'spot_id': [1,2,3,4,5],
    'Name': ['Taj Mahal', 'Gateway of India', 'Manali', 'Goa Beach', 'Mysore Palace'],
    'City': ['Agra','Mumbai','Himachal','Goa','Mysore'],
    'Latitude': [27.1751,18.9220,32.2396,15.2993,12.3052],
    'Longitude':[78.0421,72.8347,77.1887,74.1240,76.6552],
    'Rating':[4.8,4.6,4.7,4.5,4.6],
    'Cost':[500,0,10000,7000,200],
    'Category':['Historical','Monument','Hill Station','Beach','Historical'],
    'Visitors_per_year':[7000000,5000000,2000000,8000000,3000000]
})
spots.to_csv('data/tourist_spots.csv', index=False)

hotels = pd.DataFrame({
    'hotel_id':[1,2,3,4,5,6],
    'spot_id':[1,1,3,4,4,5],
    'Hotel_Name':['Hotel Agra Palace','The Taj View','Snow Peak Resort','Sea Breeze Inn','Goa Beach Resort','Royal Mysore Hotel'],
    'Price_per_night':[3000,7000,6000,3500,8000,4000],
    'Rating':[4.2,4.7,4.5,4.1,4.8,4.3],
    'Type':['Budget','Luxury','Resort','Budget','Luxury','Midrange']
})
hotels.to_csv('data/hotels.csv', index=False)

restaurants = pd.DataFrame({
    'rest_id':[1,2,3,4,5],
    'spot_id':[1,3,4,5,2],
    'Name':['Mughal Treats','Café 1947','Fisherman’s Wharf','Southern Spice','Bombay Bistro'],
    'Cuisine':['Indian','Continental','Seafood','South Indian','Indian'],
    'Avg_Cost':[700,900,1200,800,1000],
    'Rating':[4.5,4.6,4.8,4.4,4.3]
})
restaurants.to_csv('data/restaurants.csv', index=False)

activities = pd.DataFrame({
    'act_id':[1,2,3,4,5],
    'spot_id':[3,4,5,1,2],
    'Activity_Name':['Paragliding','Scuba Diving','Palace Tour','Heritage Walk','Ferry Ride'],
    'Type':['Adventure','Water Sport','Cultural','Cultural','Sightseeing'],
    'Cost':[2500,3500,500,300,100],
    'Popularity':['High','High','Medium','High','Medium']
})
activities.to_csv('data/activities.csv', index=False)

transport = pd.DataFrame({
    'trans_id':[1,2,3,4,5],
    'spot_id':[1,2,3,4,5],
    'Nearest_Airport':['Agra Airport','Mumbai Airport','Bhuntar Airport','Dabolim Airport','Mysore Airport'],
    'Distance_from_Airport_km':[12,25,50,30,10],
    'Transport_Available':['Taxi, Bus','Metro, Taxi','Bus, Taxi','Taxi','Taxi, Bus']
})
transport.to_csv('data/transport.csv', index=False)

print("All CSV files saved successfully in 'data' folder!")

spots = pd.read_csv('data/tourist_spots.csv')
hotels = pd.read_csv('data/hotels.csv')
restaurants = pd.read_csv('data/restaurants.csv')
activities = pd.read_csv('data/activities.csv')
transport = pd.read_csv('data/transport.csv')


avg_hotel = hotels.groupby('spot_id')['Price_per_night'].mean().reset_index()
avg_hotel.rename(columns={'Price_per_night':'Avg_Hotel_Price'}, inplace=True)

avg_rest = restaurants.groupby('spot_id')['Avg_Cost'].mean().reset_index()
avg_rest.rename(columns={'Avg_Cost':'Avg_Restaurant_Cost'}, inplace=True)

num_activities = activities.groupby('spot_id').size().reset_index(name='Num_Activities')


df = spots.merge(avg_hotel, on='spot_id', how='left')
df = df.merge(avg_rest, on='spot_id', how='left')
df = df.merge(num_activities, on='spot_id', how='left')

features = ['Rating', 'Cost', 'Visitors_per_year', 'Avg_Hotel_Price', 'Avg_Restaurant_Cost', 'Num_Activities']
X = df[features]

X = X.apply(pd.to_numeric, errors='coerce').fillna(0)

max_possible_k = X.shape[0]
inertia = []

for k in range(1, max_possible_k+1):
    kmeans = KMeans(n_clusters=k, random_state=42)
    kmeans.fit(X)
    inertia.append(kmeans.inertia_)

plt.figure(figsize=(8,5))
plt.plot(range(1, max_possible_k+1), inertia, marker='o')
plt.title('Elbow Method for Optimal K')
plt.xlabel('Number of Clusters (K)')
plt.ylabel('Inertia')
plt.show()

optimal_k = min(3, max_possible_k)
kmeans = KMeans(n_clusters=optimal_k, random_state=42)
df['Cluster'] = kmeans.fit_predict(X)


cluster_labels = ['Budget-Friendly', 'Luxury', 'Adventure']
unique_clusters = df['Cluster'].unique()
cluster_label_map = {c: cluster_labels[i] for i, c in enumerate(unique_clusters)}
df['Cluster_Label'] = df['Cluster'].map(cluster_label_map)

print("\nTourist spots with descriptive cluster labels:")
print(df[['spot_id','Name','Cluster','Cluster_Label']])


plt.figure(figsize=(8,6))
sns.scatterplot(data=df, x='Cost', y='Rating', hue='Cluster_Label', palette='Set1', s=100)
plt.title('Tourist Spots Clusters with Labels')
plt.xlabel('Cost')
plt.ylabel('Rating')
plt.show()


print("\nWelcome to WanderWise! Get your tourist spot recommendations.")


try:
    user_budget = float(input("Enter your maximum budget (in INR): "))
except ValueError:
    print("Invalid input! Using default budget = 10000.")
    user_budget = 10000

user_interest = input("Enter your interest (Adventure, Historical, Beach, etc.): ").strip().title()


recommended = df[
    (df['Cost'] <= user_budget) & 
    (df['Category'].str.contains(user_interest, case=False) | 
     df['Cluster_Label'].str.contains(user_interest, case=False))
]

if recommended.empty:
    print("\nNo spots found matching your preferences. Try increasing your budget or changing interest.")
else:
    print("\nRecommended Tourist Spots:")
    print(recommended[['Name', 'City', 'Cost', 'Rating', 'Cluster_Label']])

