package com.microatom.app.ui.theme

import android.app.Activity
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.SideEffect
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.toArgb
import androidx.compose.ui.platform.LocalView
import androidx.core.view.WindowCompat

private val LightColorScheme = lightColorScheme(
    primary = Color(0xFF1890FF),
    secondary = Color(0xFF52C41A),
    tertiary = Color(0xFFFAAD14),
    background = Color(0xFFF5F5F5),
    surface = Color.White,
    error = Color(0xFFFF4D4F),
)

private val DarkColorScheme = darkColorScheme(
    primary = Color(0xFF1890FF),
    secondary = Color(0xFF52C41A),
    tertiary = Color(0xFFFAAD14),
    background = Color(0xFF141414),
    surface = Color(0xFF1F1F1F),
    error = Color(0xFFFF4D4F),
)

@Composable
fun MicroAtomTheme(
    darkTheme: Boolean = isSystemInDarkTheme(),
    content: @Composable () -> Unit
) {
    val colorScheme = if (darkTheme) DarkColorScheme else LightColorScheme
    val view = LocalView.current

    if (!view.isInEditMode) {
        SideEffect {
            val window = (view.context as Activity).window
            window.statusBarColor = colorScheme.background.toArgb()
            WindowCompat.getInsetsController(window, view).isAppearanceLightStatusBars = !darkTheme
        }
    }

    MaterialTheme(
        colorScheme = colorScheme,
        content = content
    )
}
