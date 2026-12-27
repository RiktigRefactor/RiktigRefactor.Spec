# Plugins

Riktig doesn't know about frameworks and tools, but they can provide plugins that fill the gap.
A plugin can do two things: refuse more or propagate a change further.

## Refuse more

For example, pytest finds tests by a naming pattern that can be configured.
Its plugin would refuse a rename that changes whether something is recognized as a test.

## Carry a change further

For example:

- A function is an entry point named in a configuration file: renaming it could update the file too.
- A rename that touches generated code could update the code generator's input too.
- A name is part of a public API: a Claude plugin could write the notification to the API's callers.

## To design

- How plugins are found, and how they are trusted, since a plugin is code that runs with the user's permissions.
- A plugin may add refusals, but never remove one.
- Edits from a plugin join the same all-or-nothing change.
- Framework knowledge that is now inside the tools moves to plugins.

## Framework knowledge in the tools

Found on `main` on 2026-12-25:

- Python: the names that pytest looks up, with its `python_functions` and `python_classes` settings, hooks and fixtures, reported with `framework-may-use`; its `pythonpath` setting; and what code pytest may give.
  Also the names that `unittest` looks up, which are refused.
- Java: `framework-may-use` for annotations of libraries, with an exception for JUnit's in Rename; a refusal of code that uses Lombok.
- C++: refusals of names that libraries look up, such as GoogleTest's `SetUp` and `TearDown`, the `to_json` and `from_json` of nlohmann/json, fmt's `format_as`, and the `serialize` of Boost.Serialization and cereal.

Open:

- `unittest` is in the standard library, whose names the [principles](correctness-and-refusal-principles.md#members-with-a-role) have the tools refuse to change: does its knowledge move too?
- The C++ refusals protect users who have no plugin: does removing them wait until a plugin takes over?
- The C++ refusals also differ from [limitations.md](limitations.md#reflection-and-dynamic-access), which says that no refactoring refuses because of a framework's rule.

## Real cases

Found on 2026-12-27 by running the released tools on open-source projects, and running each project's build or tests before and after.
The search went looking for such cases, so it does not say how common they are.
★ marks a project that Riktig already uses for its corpus or performance runs.

### Accepted, then broke

"Silent" means that the build passed and no test failed that had not failed before.
"Warned" means a warning about the framework or the string, not `visible-outside-workspace`.
"Named by" is what still used the old name or place.

| Project | Refactoring | Named by | Result | Warned |
| --- | --- | --- | --- | --- |
| pendulum ★ | Move to Module of a pytest test, [test_behavior.py:22](https://github.com/python-pendulum/pendulum/blob/74e7b19cba01de22b8cc44612143243aff4d0813/tests/date/test_behavior.py#L22) | pytest's file pattern | silent: the test no longer runs | no |
| eShopOnWeb | Rename of a page parameter, [Index.cshtml.cs:18](https://github.com/dotnet-architecture/eShopOnWeb/blob/4da8212117e87d808d4bbc7da6286fd2147ce606/src/Web/Pages/Index.cshtml.cs#L18) | [_pagination.cshtml:4-10](https://github.com/dotnet-architecture/eShopOnWeb/blob/4da8212117e87d808d4bbc7da6286fd2147ce606/src/Web/Pages/Shared/_pagination.cshtml#L4-L10) | silent: paging stops working | no |
| microblog | Rename of a Flask view, [routes.py:56](https://github.com/miguelgrinberg/microblog/blob/a975ef64864354867c88e0ed3a17ba7d17dca752/app/main/routes.py#L56) | [routes.py:62](https://github.com/miguelgrinberg/microblog/blob/a975ef64864354867c88e0ed3a17ba7d17dca752/app/main/routes.py#L62), [routes.py:64](https://github.com/miguelgrinberg/microblog/blob/a975ef64864354867c88e0ed3a17ba7d17dca752/app/main/routes.py#L64), [routes.py:169](https://github.com/miguelgrinberg/microblog/blob/a975ef64864354867c88e0ed3a17ba7d17dca752/app/main/routes.py#L169), [base.html:30](https://github.com/miguelgrinberg/microblog/blob/a975ef64864354867c88e0ed3a17ba7d17dca752/app/templates/base.html#L30) | silent: the login page fails | no |
| commons-cli | Make Method Static of a JUnit test, [TypeHandlerTest.java:192](https://github.com/apache/commons-cli/blob/b9cbbbf9ca965e04f63289989893cb04631aaa48/src/test/java/org/apache/commons/cli/TypeHandlerTest.java#L192) | JUnit, which skips static tests | silent: the test no longer runs | yes |
| hamcrest ★ | Make Method Static of a JUnit test, [MatcherAssertTest.java:50](https://github.com/hamcrest/JavaHamcrest/blob/3d58e993a5d12e65ec1309497cf8fab4bf5f3645/hamcrest/src/test/java/org/hamcrest/MatcherAssertTest.java#L50) | JUnit, which skips static tests | silent: the test no longer runs | yes |
| MediatR ★ | Make Method Static of an xUnit test, [SendTests.cs:215](https://github.com/jbogard/MediatR/blob/1fad4c7a35c8dd4e733a0f8d43e28eddc1aa5f5b/test/MediatR.Tests/SendTests.cs#L215) | xUnit, which passes no arguments | build fails | no |
| DesktopClock (WPF) | Rename, and Move Static Member, [HeightScaleConverter.cs:12](https://github.com/danielchalmers/DesktopClock/blob/56c1520f7cd229074aea78957eca5e7c8fd3daea/DesktopClock/Utilities/HeightScaleConverter.cs#L12) | [MainWindow.xaml:61](https://github.com/danielchalmers/DesktopClock/blob/56c1520f7cd229074aea78957eca5e7c8fd3daea/DesktopClock/MainWindow.xaml#L61) | build fails | no |
| spring-petclinic | Rename of a Spring Data query, [OwnerRepository.java:45](https://github.com/spring-projects/spring-petclinic/blob/3be767b4d6ebde5e331302c546d31a3e6884737c/src/main/java/org/springframework/samples/petclinic/owner/OwnerRepository.java#L45) | Spring Data, which reads the query from the name | tests fail | no |
| spring-petclinic | Rename of a getter, [Vet.java:66](https://github.com/spring-projects/spring-petclinic/blob/3be767b4d6ebde5e331302c546d31a3e6884737c/src/main/java/org/springframework/samples/petclinic/vet/Vet.java#L66) | [vetList.html:21](https://github.com/spring-projects/spring-petclinic/blob/3be767b4d6ebde5e331302c546d31a3e6884737c/src/main/resources/templates/vets/vetList.html#L21) | a test fails | no |
| Flask tutorial | Rename of a view, [auth.py:47](https://github.com/pallets/flask/blob/49943b5a94413a530761350f04e896f76e8d620e/examples/tutorial/flaskr/auth.py#L47) | [base.html:11](https://github.com/pallets/flask/blob/49943b5a94413a530761350f04e896f76e8d620e/examples/tutorial/flaskr/templates/base.html#L11) | tests fail | no |
| eShopOnWeb | Rename of a minimal API parameter, [CatalogItemListPagedEndpoint.cs:32](https://github.com/dotnet-architecture/eShopOnWeb/blob/4da8212117e87d808d4bbc7da6286fd2147ce606/src/PublicApi/CatalogItemEndpoints/CatalogItemListPagedEndpoint.cs#L32) | query strings | tests fail | no |
| Radarr ★ | Rename of an NUnit test source, [SentryTarget.cs:62](https://github.com/Radarr/Radarr/blob/e4072a15adfa6922d3a5732b6a00ccd5cabdf7b9/src/NzbDrone.Common/Instrumentation/Sentry/SentryTarget.cs#L62) | [SentryTargetFixture.cs:102](https://github.com/Radarr/Radarr/blob/e4072a15adfa6922d3a5732b6a00ccd5cabdf7b9/src/NzbDrone.Common.Test/InstrumentationTests/SentryTargetFixture.cs#L102) | a test fails | yes |
| commons-cli | Rename of a JUnit method source, [TypeHandlerTest.java:79](https://github.com/apache/commons-cli/blob/b9cbbbf9ca965e04f63289989893cb04631aaa48/src/test/java/org/apache/commons/cli/TypeHandlerTest.java#L79) | [TypeHandlerTest.java:185](https://github.com/apache/commons-cli/blob/b9cbbbf9ca965e04f63289989893cb04631aaa48/src/test/java/org/apache/commons/cli/TypeHandlerTest.java#L185) | a test fails | yes |
| Flask tutorial | Rename of a pytest fixture, [conftest.py:42](https://github.com/pallets/flask/blob/49943b5a94413a530761350f04e896f76e8d620e/examples/tutorial/tests/conftest.py#L42) | [test_db.py:19](https://github.com/pallets/flask/blob/49943b5a94413a530761350f04e896f76e8d620e/examples/tutorial/tests/test_db.py#L19) | a test fails | yes |

Accepted without such a warning, and less certain:

- DesktopClock (WPF), where the effect at run time was not seen: Rename of [Settings.cs:247](https://github.com/danielchalmers/DesktopClock/blob/56c1520f7cd229074aea78957eca5e7c8fd3daea/DesktopClock/Properties/Settings.cs#L247), bound in [MainWindow.xaml:128](https://github.com/danielchalmers/DesktopClock/blob/56c1520f7cd229074aea78957eca5e7c8fd3daea/DesktopClock/MainWindow.xaml#L128), [SettingsWindow.xaml:454](https://github.com/danielchalmers/DesktopClock/blob/56c1520f7cd229074aea78957eca5e7c8fd3daea/DesktopClock/SettingsWindow.xaml#L454) and [SettingsWindow.xaml:460](https://github.com/danielchalmers/DesktopClock/blob/56c1520f7cd229074aea78957eca5e7c8fd3daea/DesktopClock/SettingsWindow.xaml#L460); and of [MainWindow.xaml.cs:49](https://github.com/danielchalmers/DesktopClock/blob/56c1520f7cd229074aea78957eca5e7c8fd3daea/DesktopClock/MainWindow.xaml.cs#L49), bound in [MainWindow.xaml:46](https://github.com/danielchalmers/DesktopClock/blob/56c1520f7cd229074aea78957eca5e7c8fd3daea/DesktopClock/MainWindow.xaml#L46).
- lucene-solr ★: Rename of [KeywordAttributeImpl.java:25](https://github.com/apache/lucene-solr/blob/30b22298bacb5238437864128bc9005d49d0d3ed/lucene/core/src/java/org/apache/lucene/analysis/tokenattributes/KeywordAttributeImpl.java#L25) changes the output of `reflectAsString`, which is Lucene's own reflection and not a framework.

### Rightly refused

The same change made by hand broke something, or changed what the program does.

- cookiecutter: Rename of [generate.py:327](https://github.com/cookiecutter/cookiecutter/blob/c88fbe921c97c58b65f1883ba90a0ab53cc91b34/cookiecutter/generate.py#L327), which a mock names in [test_main.py:17](https://github.com/cookiecutter/cookiecutter/blob/c88fbe921c97c58b65f1883ba90a0ab53cc91b34/tests/test_main.py#L17); Move to Module of [prompt.py:406](https://github.com/cookiecutter/cookiecutter/blob/c88fbe921c97c58b65f1883ba90a0ab53cc91b34/cookiecutter/prompt.py#L406); Rename of a click parameter, [cli.py:184](https://github.com/cookiecutter/cookiecutter/blob/c88fbe921c97c58b65f1883ba90a0ab53cc91b34/cookiecutter/cli.py#L184).
- microblog: Rename of an SQLAlchemy model, [models.py:338](https://github.com/miguelgrinberg/microblog/blob/a975ef64864354867c88e0ed3a17ba7d17dca752/app/models.py#L338), which changes the name of its table.
- Flask tutorial: Rename of the parameter of a view, [blog.py:88](https://github.com/pallets/flask/blob/49943b5a94413a530761350f04e896f76e8d620e/examples/tutorial/flaskr/blog.py#L88); Move to Module of [db.py:42](https://github.com/pallets/flask/blob/49943b5a94413a530761350f04e896f76e8d620e/examples/tutorial/flaskr/db.py#L42).
- DesktopClock (WPF): Rename of an event handler, [MainWindow.xaml.cs:594](https://github.com/danielchalmers/DesktopClock/blob/56c1520f7cd229074aea78957eca5e7c8fd3daea/DesktopClock/MainWindow.xaml.cs#L594), named in [MainWindow.xaml:29](https://github.com/danielchalmers/DesktopClock/blob/56c1520f7cd229074aea78957eca5e7c8fd3daea/DesktopClock/MainWindow.xaml#L29). Changing both files by hand builds.
- abseil ★: Move Static Member of `PrintTo`, [cordz_test.cc:52](https://github.com/abseil/abseil-cpp/blob/c8713eceb8a95713b52c067c735ef4dd8cdba460/absl/strings/cordz_test.cc#L52); Rename of `AbslStringify`, [str_cat_test.cc:714](https://github.com/abseil/abseil-cpp/blob/c8713eceb8a95713b52c067c735ef4dd8cdba460/absl/strings/str_cat_test.cc#L714).
- Bear: Rename of `from_json`, [Configuration.cc:30](https://github.com/rizsotto/Bear/blob/14c2e0174a7196040cc54584465600fc4e1ea946/source/citnames/source/Configuration.cc#L30).

### Needlessly refused

The same change made by hand passed the same tests.

- cookiecutter: Reorder Parameters of a click command, [cli.py:171](https://github.com/cookiecutter/cookiecutter/blob/c88fbe921c97c58b65f1883ba90a0ab53cc91b34/cookiecutter/cli.py#L171).
- pendulum ★: Introduce Parameter with a default value in a pytest fixture, [test_behavior.py:18](https://github.com/python-pendulum/pendulum/blob/74e7b19cba01de22b8cc44612143243aff4d0813/tests/date/test_behavior.py#L18).
- FTXUI: Rename of `size`, [radiobox.cpp:166](https://github.com/ArthurSonzogni/FTXUI/blob/485a71504c6bd7125d77947019efeaac04b692c3/src/ftxui/component/radiobox.cpp#L166).
- Bear: Rename of `to_json`, [Output.cc:186](https://github.com/rizsotto/Bear/blob/14c2e0174a7196040cc54584465600fc4e1ea946/source/citnames/source/Output.cc#L186), and `from_json`, [Output.cc:203](https://github.com/rizsotto/Bear/blob/14c2e0174a7196040cc54584465600fc4e1ea946/source/citnames/source/Output.cc#L203), which only the project itself calls.
- jmxfetch (Lombok), where the tests that need Docker could not run: Rename of [AppConfig.java:149](https://github.com/DataDog/jmxfetch/blob/859d091856c8d9806c4a36d55b3b464952121575/src/main/java/org/datadog/jmxfetch/AppConfig.java#L149), Extract Constant in [AppConfig.java:110](https://github.com/DataDog/jmxfetch/blob/859d091856c8d9806c4a36d55b3b464952121575/src/main/java/org/datadog/jmxfetch/AppConfig.java#L110), and Rename of [App.java:291](https://github.com/DataDog/jmxfetch/blob/859d091856c8d9806c4a36d55b3b464952121575/src/main/java/org/datadog/jmxfetch/App.java#L291).
