# Parallel Processing Guide

## Overview

The parallel processing system allows generating multiple videos simultaneously using worker threads, significantly reducing total generation time.

## Files

### Sequential Version (Original)
- **File:** `generate_supervised.py`
- **Processing:** One video at a time
- **Usage:** Simple, predictable, lower resource usage
- **Best for:** Single video generation, debugging

### Parallel Version (New)
- **File:** `generate_supervised_parallel.py`
- **Processing:** Multiple videos simultaneously
- **Usage:** Faster batch generation
- **Best for:** Large batches (5+ videos)

## Usage

### Basic Parallel Generation

```bash
# Generate 5 videos with 3 parallel workers
python generate_supervised_parallel.py --count 5 --workers 3

# Generate 10 videos with 4 parallel workers
python generate_supervised_parallel.py --count 10 --workers 4

# Category filtering with parallel processing
python generate_supervised_parallel.py --count 5 --workers 3 --category algebra

# Test mode (1 video, no rendering)
python generate_supervised_parallel.py --test

# Script generation only (no video rendering)
python generate_supervised_parallel.py --count 5 --workers 3 --no-render
```

### Performance Comparison

**Sequential Processing:**
```bash
python generate_supervised.py --count 5
# Estimated time: 5 videos × 3 minutes = 15 minutes
```

**Parallel Processing (3 workers):**
```bash
python generate_supervised_parallel.py --count 5 --workers 3
# Estimated time: 5 minutes (3x speedup)
```

## Architecture

### Two-Stage Parallel Processing

#### Stage 1: Script Generation (Parallel)
```
Worker 1: Problem A → Narration → Audio → Supervision → Script A
Worker 2: Problem B → Narration → Audio → Supervision → Script B  
Worker 3: Problem C → Narration → Audio → Supervision → Script C
[Progress tracking as each completes]
```

#### Stage 2: Video Rendering (Parallel)
```
Worker 1: Script A → Render → Merge Audio → Final A
Worker 2: Script B → Render → Merge Audio → Final B
Worker 3: Script C → Render → Merge Audio → Final C
[Progress tracking as each completes]
```

## Key Features

### 1. Thread-Safe Logging
- Each worker thread logs with `[WorkerName]` prefix
- Logs are synchronized to prevent interleaving
- Progress tracking shows completion status

### 2. Resource Management
- ThreadPoolExecutor manages worker pool
- Automatically adjusts workers to match video count
- Graceful shutdown on completion or error

### 3. Error Handling
- Each worker operates independently
- Failures in one worker don't affect others
- Detailed error tracking per video

### 4. Progress Monitoring
```
📊 Progress: 1/5 problems processed
📊 Progress: 2/5 problems processed
📊 Progress: 3/5 problems processed
...
✅ Script generation complete: 4/5 approved

📊 Render Progress: 1/4
📊 Render Progress: 2/4
...
✅ Rendering complete: 4/4 videos rendered
```

## Worker Count Recommendations

### CPU-Bound Tasks (Script Generation)
- **Recommended:** 2-4 workers
- **Reason:** API rate limits, validation overhead
- **Too many:** Diminishing returns, API throttling

### I/O-Bound Tasks (Video Rendering)
- **Recommended:** 2-3 workers
- **Reason:** Manim rendering is CPU-intensive per video
- **Too many:** CPU thrashing, slower overall

### General Guidelines
```
Videos  | Recommended Workers | Expected Speedup
--------|---------------------|------------------
1-2     | 1 (sequential)      | 1x (baseline)
3-5     | 2-3 workers         | 2-2.5x faster
6-10    | 3-4 workers         | 2.5-3x faster
10+     | 4 workers (max)     | 3-3.5x faster
```

## Performance Metrics

### Sequential vs Parallel (Example)

**Test Case:** 6 videos, algebra category

**Sequential:**
```
Duration: 18 minutes
Throughput: 1 video per 3 minutes
Resource usage: Low, steady
```

**Parallel (3 workers):**
```
Duration: 7 minutes  
Throughput: 3 videos per 3 minutes (parallel)
Resource usage: Moderate, bursty
Speedup: 2.6x faster
```

## Limitations

### 1. API Rate Limits
- Claude Bedrock: Concurrent request limits
- Gemini Vision: Requests per minute
- **Solution:** Limit workers to 3-4 max

### 2. Memory Usage
- Each worker loads separate models
- Memory usage scales with worker count
- **Recommendation:** Monitor RAM, use 3 workers max

### 3. Disk I/O
- Parallel writes to output directories
- Potential bottleneck on slow drives
- **Solution:** SSD recommended for parallel processing

## Advanced Usage

### Optimal Configuration for Different Scenarios

**Quick Testing (Fast feedback):**
```bash
python generate_supervised_parallel.py --test
# 1 video, no rendering, ~30 seconds
```

**Daily Batch (Balanced):**
```bash
python generate_supervised_parallel.py --count 5 --workers 3
# 5 videos, good speedup, manageable resources
```

**Large Production Batch:**
```bash
python generate_supervised_parallel.py --count 20 --workers 4
# Maximum throughput, requires monitoring
```

**Category-Specific Batches:**
```bash
# Physics videos (3 workers)
python generate_supervised_parallel.py --count 10 --workers 3 --category physics

# Multiple categories in parallel (run separately)
python generate_supervised_parallel.py --count 5 --workers 2 --category math &
python generate_supervised_parallel.py --count 5 --workers 2 --category physics &
```

## Monitoring

### Log Output Format
```
2026-05-29 00:05:21 - [ScriptGen-1 ] - INFO - 🔧 Worker-1: Starting geo_003
2026-05-29 00:05:24 - [ScriptGen-2 ] - INFO - 🔧 Worker-2: Starting algebra_042
2026-05-29 00:05:27 - [ScriptGen-3 ] - INFO - 🔧 Worker-3: Starting physics_015
...
2026-05-29 00:06:15 - [ScriptGen-1 ] - INFO - ✅ Worker-1: geo_003 APPROVED (85/100, 1 attempt)
2026-05-29 00:06:18 - [ScriptGen-2 ] - INFO - ❌ Worker-2: algebra_042 FAILED after 3 attempts
...
```

### Progress Indicators
- 🔧 Worker starting
- 🎵 Audio generated
- 📝 Supervision in progress
- ✅ Success
- ❌ Failure
- 📊 Progress update

## Troubleshooting

### Issue: Workers timing out
**Solution:** Reduce worker count or increase timeout in supervisor

### Issue: API rate limit errors
**Solution:** Reduce worker count to 2-3

### Issue: High memory usage
**Solution:** Reduce worker count or process in smaller batches

### Issue: Some workers stuck
**Solution:** Each worker has independent timeout, system will continue

## Best Practices

1. **Start Small:** Test with 2 workers before scaling up
2. **Monitor Resources:** Watch CPU, memory, and disk during first run
3. **Category Batching:** Process same category together for better performance
4. **Error Recovery:** Review failed items and retry separately
5. **Logs:** Check `logs/supervised_parallel_*.json` for detailed results

## Future Enhancements

- [ ] Dynamic worker adjustment based on system load
- [ ] Distributed processing across multiple machines
- [ ] Queue-based system for continuous processing
- [ ] Real-time monitoring dashboard
- [ ] Automatic retry of failed items

## Summary

Parallel processing provides **2-3x speedup** for batch video generation with minimal additional complexity. Use 3 workers as the sweet spot between performance and resource usage.
