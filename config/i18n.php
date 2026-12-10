<?php

/**
 * EAIFR bilingual support (English + French), kept out of src/.
 *
 * English lives at the normal URLs; French mirrors every public page under
 * /fr (e.g. /about → /fr/about). index.php calls detect() before the request
 * is built and boot() once the app exists:
 *
 *   - detect()  strips a leading /fr from REQUEST_URI so the stock router
 *               matches, and remembers the language.
 *   - boot()    registers Twig globals and helpers for the theme:
 *                 lang            'en' | 'fr'
 *                 page_path       the path without the /fr prefix
 *                 'Text'|t        UI string from config/lang/fr/*.php
 *                 tf(entry, 'f')  entry field, preferring `f_fr` in French
 *                 date|ldate(fmt) date with French month/day names
 *   - localize() prefixes internal links in the French HTML with /fr, so
 *                hard-coded links and links inside markdown bodies stay in
 *                French. Assets (/uploads, …) and anything marked
 *                hreflang="en" or data-lang-keep are left alone.
 */

declare(strict_types=1);

final class EaifrI18n
{
    public const LANGS = ['en', 'fr'];

    public static string $lang = 'en';
    public static string $path = '/';

    /** @var array<string,string>|null */
    private static ?array $dict = null;

    public static function detect(): void
    {
        $uri  = (string) ($_SERVER['REQUEST_URI'] ?? '/');
        $path = parse_url($uri, PHP_URL_PATH);
        $path = is_string($path) && $path !== '' ? $path : '/';

        if ($path === '/fr' || str_starts_with($path, '/fr/')) {
            self::$lang = 'fr';
            $stripped = substr($path, 3);
            $stripped = $stripped === '' ? '/' : $stripped;
            $query = parse_url($uri, PHP_URL_QUERY);
            $_SERVER['REQUEST_URI'] = $stripped . (is_string($query) && $query !== '' ? '?' . $query : '');
            $path = $stripped;
        }
        self::$path = $path;
    }

    public static function boot(\Pebblestack\Core\App $app): void
    {
        $env = $app->view->env();
        $env->addGlobal('lang', self::$lang);
        $env->addGlobal('page_path', self::$path);
        $env->addGlobal('app_request_path', self::$path);

        $env->addFilter(new \Twig\TwigFilter('t', fn (?string $s): string => self::t((string) $s)));
        $env->addFilter(new \Twig\TwigFilter('ldate', fn ($date, string $format) => self::date($env, $date, $format)));
        $env->addFunction(new \Twig\TwigFunction('tf', fn ($entry, string $field, mixed $default = '') => self::field($entry, $field, $default)));
        $env->addFunction(new \Twig\TwigFunction('lang_url', fn (string $path, ?string $lang = null) => self::url($path, $lang ?? self::$lang)));
    }

    public static function t(string $s): string
    {
        if (self::$lang === 'en' || $s === '') {
            return $s;
        }
        return self::dict()[$s] ?? $s;
    }

    /** Entry field in the current language, falling back to English. */
    public static function field(mixed $entry, string $field, mixed $default = ''): mixed
    {
        if (!$entry instanceof \Pebblestack\Models\Entry) {
            return $default;
        }
        if (self::$lang !== 'en') {
            $local = $entry->field($field . '_' . self::$lang);
            if (is_string($local) && trim($local) !== '') {
                return $local;
            }
        }
        $value = $entry->field($field, $default);
        return ($value === null || $value === '') ? $default : $value;
    }

    public static function url(string $path, string $lang): string
    {
        $path = '/' . ltrim($path, '/');
        if ($lang === 'en') {
            return $path;
        }
        return '/' . $lang . ($path === '/' ? '' : $path);
    }

    private static function date(\Twig\Environment $env, mixed $date, string $format): string
    {
        $out = twig_date_format_filter_compat($env, $date, $format);
        if (self::$lang !== 'fr') {
            return $out;
        }
        static $map = [
            'January' => 'janvier', 'February' => 'février', 'March' => 'mars', 'April' => 'avril',
            'May' => 'mai', 'June' => 'juin', 'July' => 'juillet', 'August' => 'août',
            'September' => 'septembre', 'October' => 'octobre', 'November' => 'novembre', 'December' => 'décembre',
            'Jan' => 'janv.', 'Feb' => 'févr.', 'Mar' => 'mars', 'Apr' => 'avr.', 'Jun' => 'juin',
            'Jul' => 'juil.', 'Aug' => 'août', 'Sep' => 'sept.', 'Oct' => 'oct.', 'Nov' => 'nov.', 'Dec' => 'déc.',
            'Monday' => 'lundi', 'Tuesday' => 'mardi', 'Wednesday' => 'mercredi', 'Thursday' => 'jeudi',
            'Friday' => 'vendredi', 'Saturday' => 'samedi', 'Sunday' => 'dimanche',
        ];
        return preg_replace_callback('/\b[A-Z][a-z]+\b/', fn ($m) => $map[$m[0]] ?? $m[0], $out) ?? $out;
    }

    /** @return array<string,string> */
    private static function dict(): array
    {
        if (self::$dict === null) {
            self::$dict = [];
            foreach (glob(__DIR__ . '/lang/' . self::$lang . '/*.php') ?: [] as $file) {
                $part = require $file;
                if (is_array($part)) {
                    self::$dict = array_merge(self::$dict, $part);
                }
            }
        }
        return self::$dict;
    }

    /** Prefix internal page links in a French HTML document with /fr. */
    public static function localize(string $html): string
    {
        if (self::$lang === 'en') {
            return $html;
        }
        $prefix = '/' . self::$lang;
        $skip = 'uploads|assets|admin|install|sitemap\.xml|robots\.txt|favicon|' . self::$lang . '(?:[\/"#?]|$)';
        $out = preg_replace_callback(
            '/<(a|form|link)\b[^>]*>/i',
            static function (array $tag) use ($prefix, $skip): string {
                if (preg_match('/\b(hreflang|data-lang-keep)\b/i', $tag[0])) {
                    return $tag[0];
                }
                if (stripos($tag[0], '<link') === 0 && !preg_match('/rel="canonical"/i', $tag[0])) {
                    return $tag[0];
                }
                return preg_replace_callback(
                    '/(\s(?:href|action)=")(\/(?!\/)(?!(?:' . $skip . '))[^"]*)"/i',
                    static fn (array $m): string => $m[1] . ($m[2] === '/' ? $prefix : $prefix . $m[2]) . '"',
                    $tag[0],
                ) ?? $tag[0];
            },
            $html,
        );
        return $out ?? $html;
    }

    /** Rewrite a redirect target sent while rendering a French page. */
    public static function localizeHeaders(): void
    {
        if (self::$lang === 'en' || headers_sent()) {
            return;
        }
        foreach (headers_list() as $h) {
            if (stripos($h, 'Location:') === 0) {
                $loc = trim(substr($h, 9));
                if (str_starts_with($loc, '/') && !str_starts_with($loc, '//') && !preg_match('#^/(admin|install|fr)(/|$)#', $loc)) {
                    header('Location: /' . self::$lang . ($loc === '/' ? '' : $loc), true);
                }
            }
        }
    }
}

/** Twig's |date filter as a plain call, across Twig 3 minor versions. */
function twig_date_format_filter_compat(\Twig\Environment $env, mixed $date, string $format): string
{
    if (class_exists(\Twig\Extension\CoreExtension::class) && method_exists(\Twig\Extension\CoreExtension::class, 'formatDate')) {
        return $env->getExtension(\Twig\Extension\CoreExtension::class)->formatDate($date, $format);
    }
    return \twig_date_format_filter($env, $date, $format);
}
