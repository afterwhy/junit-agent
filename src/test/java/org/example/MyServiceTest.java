package org.example;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import org.junit.jupiter.api.Test;

public class MyServiceTest {

    private final MyService myService = new MyService();

    @Test
    public void testDivideSuccess() {
        assertEquals(5, myService.divide(10, 2));
        assertEquals(3, myService.divide(9, 3));
        assertEquals(-4, myService.divide(8, -2));
        assertEquals(6, myService.divide(-12, -2));
    }

    @Test
    public void testDivideByZero() {
        assertThrows(IllegalArgumentException.class, () -> myService.divide(5, 0));
    }
}