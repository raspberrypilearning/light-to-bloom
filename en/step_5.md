## Make your flower bloom

The starter sends `0.5` to the flower again and again. What would happen if it sent `0` or `1`?

--- task ---

In **main.py**, find `readings["light"] = 0.5` **inside the loop**. Change the number to `0`. At the bottom of the file, replace `print("Your flower starter is ready.")` with a call to your main function.

```python
main()
```

Save and run the file. Open the address from the Shell and look at the petals. Stop the program, change the light value in the loop to `1`, save and run again. You have found the two ends of the flower’s movement.

--- /task ---

--- task ---

Stop the program. Replace the fixed light value in the loop with the reading from your sensor. Keep the indentation of the line you are changing.

```python
readings["light"] = ldr.value
```

The loop samples the light every 100 milliseconds. The supplied `connection.update(readings)` line shares the latest value with the browser.

--- /task ---

### Now run your code

--- task ---

Save and run **main.py**. Keep the flower page open. Slowly pass your hand over the LDR, then move it away. Can you hold the petals partway open?

If the petals move only a little, open `/data` in another tab. Shade the sensor, refresh that tab, and compare the number with your bright reading. You will use those two readings to give the flower its full movement.

--- /task ---
