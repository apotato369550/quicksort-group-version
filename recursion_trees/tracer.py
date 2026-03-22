import json
import copy
import os

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def val(e):
    """Return the numeric value of an element (int or tagged dict)."""
    return e["v"] if isinstance(e, dict) else e


def elem_lt(a, b):
    return val(a) < val(b)


def elem_ge(a, b):
    return val(a) >= val(b)


# ---------------------------------------------------------------------------
# Lomuto tracer
# ---------------------------------------------------------------------------

def lomuto_trace(arr):
    """Return a recursive node tree tracing Lomuto partitioning."""
    arr = list(arr)  # work on a local copy so subarrays are stable snapshots

    if len(arr) == 0:
        return {"subarray": [], "pivot": None, "left": None, "mid": None, "right": None}
    if len(arr) == 1:
        return {"subarray": arr, "pivot": arr[0], "left": None, "mid": None, "right": None}

    pivot = arr[-1]

    # Partition: build left (< pivot) and right (>= pivot, excluding pivot itself)
    left_part = []
    right_part = []
    for e in arr[:-1]:
        if elem_lt(e, pivot):
            left_part.append(e)
        else:
            right_part.append(e)

    # Recurse (always — empty partitions become explicit leaf nodes)
    left_node = lomuto_trace(left_part)
    right_node = lomuto_trace(right_part)

    # The pivot lands in its final sorted position between left and right.
    # Inject it as a mid leaf so reading all leaves left→right yields the sorted array.
    pivot_leaf = {"subarray": [pivot], "pivot": pivot, "left": None, "mid": None, "right": None}

    return {
        "subarray": arr,
        "pivot": pivot,
        "left": left_node,
        "mid": pivot_leaf,
        "right": right_node,
    }


# ---------------------------------------------------------------------------
# Hoare tracer
# ---------------------------------------------------------------------------

def hoare_trace(arr):
    """Return a recursive node tree tracing Hoare partitioning (middle-element pivot).

    Matches the reference implementation:
        pivot = list[(high+low)/2]
        i = low - 1;  j = high + 1
        while(1) {
            while(i < high && list[++i] < pivot);
            while(j > low  && list[--j] > pivot);
            if (i >= j) return j;
            swap(list[i], list[j]);
        }
    """
    arr = list(arr)

    if len(arr) == 0:
        return {"subarray": [], "pivot": None, "left": None, "right": None}
    if len(arr) == 1:
        return {"subarray": arr, "pivot": arr[0], "left": None, "right": None}

    work = list(arr)
    low, high = 0, len(work) - 1

    pivot = work[(high + low) // 2]
    pv = val(pivot)

    i = low - 1
    j = high + 1

    while True:
        # while(i < high && list[++i] < pivot)
        i += 1
        while i < high and val(work[i]) < pv:
            i += 1
        # while(j > low && list[--j] > pivot)
        j -= 1
        while j > low and val(work[j]) > pv:
            j -= 1

        if i >= j:
            break
        work[i], work[j] = work[j], work[i]

    # j is the partition index: left = work[0..j], right = work[j+1..]
    left_part = work[:j + 1]
    right_part = work[j + 1:]

    left_node = hoare_trace(left_part)
    right_node = hoare_trace(right_part)

    return {
        "subarray": arr,  # original ordering before partition
        "pivot": pivot,
        "left": left_node,
        "right": right_node,
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    arr = [10, {"v": 40, "tag": "B"}, 70, {"v": 40, "tag": "R"}, 30, 60, 80, 20, 50]

    out_dir = os.path.dirname(os.path.abspath(__file__))

    lomuto_tree = lomuto_trace(copy.deepcopy(arr))
    lomuto_path = os.path.join(out_dir, "trace_lomuto.json")
    with open(lomuto_path, "w") as f:
        json.dump(lomuto_tree, f, indent=2)
    print("Wrote trace_lomuto.json")

    hoare_tree = hoare_trace(copy.deepcopy(arr))
    hoare_path = os.path.join(out_dir, "trace_hoare.json")
    with open(hoare_path, "w") as f:
        json.dump(hoare_tree, f, indent=2)
    print("Wrote trace_hoare.json")


if __name__ == "__main__":
    main()
