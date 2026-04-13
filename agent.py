import heapq

def heuristic(a, b):
    # Manhattan distance
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

def a_star_generator(grid_width, grid_height, start, target, obstacles):
    """
    A* algorithm designed as a generator. 
    This allows the GUI to pull execution step-by-step and animate the process.
    """
    open_set = []
    heapq.heappush(open_set, (0, start))
    came_from = {}
    
    g_score = {start: 0}
    f_score = {start: heuristic(start, target)}
    
    # open_set_hash helps keep track of what's currently in the priority queue
    open_set_hash = {start}
    closed_set = set()

    while open_set:
        # Get the node with the lowest f_score
        current = heapq.heappop(open_set)[1]
        open_set_hash.remove(current)

        if current == target:
            # We found the target. Reconstruct the path.
            path = []
            while current in came_from:
                path.append(current)
                current = came_from[current]
            path.append(start)
            path.reverse()
            yield {'type': 'path', 'path': path}
            return

        closed_set.add(current)
        
        # Yield the current node being explored so the GUI can animate it being "closed/processed"
        yield {'type': 'current', 'node': current}

        # Find valid neighbors (Up, Down, Left, Right)
        neighbors = [
            (current[0]+1, current[1]),
            (current[0]-1, current[1]),
            (current[0], current[1]+1),
            (current[0], current[1]-1)
        ]

        for neighbor in neighbors:
            if 0 <= neighbor[0] < grid_width and 0 <= neighbor[1] < grid_height:
                if neighbor in obstacles or neighbor in closed_set:
                    continue # Skip obstacles or already-processed nodes

                tentative_g_score = g_score[current] + 1

                if neighbor not in g_score or tentative_g_score < g_score[neighbor]:
                    # This path to neighbor is better than any previous one
                    came_from[neighbor] = current
                    g_score[neighbor] = tentative_g_score
                    f_score[neighbor] = tentative_g_score + heuristic(neighbor, target)
                    if neighbor not in open_set_hash:
                        heapq.heappush(open_set, (f_score[neighbor], neighbor))
                        open_set_hash.add(neighbor)
                        
                        # Yield newly discovered nodes so the GUI can color them as "queued/open"
                        yield {'type': 'open', 'node': neighbor}

    # If the queue runs out and we haven't hit the target, there is no path.
    yield {'type': 'no_path'}
