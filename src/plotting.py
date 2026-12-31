from main import dict1, nodeData
from path_generation import calculate2DDistances

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.offsetbox import OffsetImage, AnnotationBbox
import matplotlib.image as mpimg
import matplotlib.animation as animation
import depot_trips as dt

#Plotting out route using matplotlib
def labelClusterOrder(labelsUnordered, dict1= dict1):
    orderedClusterLabels = []
    route = dict1.get("route")
    for node in route:
        orderedClusterLabels.append(labelsUnordered[node])
    return orderedClusterLabels

def labelDepots(route):
    listOut = []
    for node in route:
        if node in dt.depotList:
            listOut.append(0)
        else:
            listOut.append(1)
    return listOut
    
def XYSplit(route):
    X= []
    Y=[]
    for point in route:
        X.append(nodeData.loc[nodeData["NodeNumber"] == point]["X"])
        Y.append(nodeData.loc[nodeData["NodeNumber"] == point]["Y"])
    return X, Y

def interpolate_path(x_list, y_list, steps_per_segment=30):
    path_x, path_y = [], []
    for i in range(len(x_list) - 1):
        segment_x = np.linspace(x_list[i], x_list[i+1], steps_per_segment)
        segment_y = np.linspace(y_list[i], y_list[i+1], steps_per_segment)
        path_x.extend(segment_x)
        path_y.extend(segment_y)
    return path_x, path_y

#broken?
def plot_and_animate_route(x_coords, y_coords, node_labels, title, distance_text, car_src):
    path_x, path_y = interpolate_path(x_coords, y_coords)

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(x_coords, y_coords, linestyle='--', color='gray', alpha=0.5)
    ax.scatter(x_coords, y_coords, c=node_labels, zorder=2)
    ax.set_title(title)
    fig.text(0.5, 0.01, distance_text, horizontalalignment="center")

    car_img = mpimg.imread(car_src)  # Make sure file is in the same folder
    imagebox = OffsetImage(car_img, zoom=0.08)  # Adjust zoom as needed
    car = AnnotationBbox(imagebox, (path_x[0], path_y[0]), frameon=False)
    ax.add_artist(car)

    def update(frame):
        car.xybox = (path_x[frame], path_y[frame])
        return car,

    ani = animation.FuncAnimation(
        fig, update, frames=len(path_x), interval=5, blit=True
    )

    plt.show()

def plotFromOptimisation(route, diste, label, car_photo = car_photo_src):
    X, Y = XYSplit(route)
    nodeLabelListofRoute = labelDepots(route)
    dist = calculate2DDistances(diste)
    plot_and_animate_route(
        X, Y, nodeLabelListofRoute,
        label,
        f"Route Distance: {dist}", car_photo
)
