# AI maths and statistics

Start here: say the concept in your own words, draw the worked scenario, answer aloud, then try a small independent exercise. These are fictional teaching examples, not actual company interview questions.

## Start from zero: mental vocabulary
- **Scalar, vector, matrix, tensor:** a scalar is one number, vector an ordered list, matrix a rectangular array, tensor a multidimensional numeric array. Shapes encode dimensions; a dot product sums elementwise products.
- **Linear transformation:** matrix multiplication maps input coordinates to output coordinates; neural layers often add bias and nonlinear activation.
- **Loss / gradient / learning rate:** loss measures objective error; gradient is the local sensitivity to parameters; learning rate controls update step size. Stochastic Gradient Descent (SGD) uses gradient estimates from sampled training examples/batches.
- **Probability:** a number from 0 to 1 for an event. Conditional probability updates given evidence. Bayes' rule: P(A|B) = P(B|A)P(A)/P(B), for P(B)>0. Precision = true positives / predicted positives; recall = true positives / actual positives.
- **Sample / uncertainty:** a sample estimates a population quantity; variance and standard error quantify different forms of variation. Confidence intervals describe a procedure, not certainty about one fitted model. Independence and representativeness matter.
**Learn in this order:** vector geometry -> matrix shapes -> loss/gradient -> conditional probability -> uncertainty. Compute every worked calculation by hand before using code.

<!-- study-experiments:start -->

## Illustrated study experiments

### How does a vector capture similarity?

A vector is an ordered list of numbers.

[Read the related chapter in the updated 2027 notebook](../notebooks/11-ai-maths-statistics.pdf#page=7)

**Meaning:** The dot product multiplies corresponding coordinates and sums them. Cosine similarity divides by both vector lengths, so it compares direction rather than raw magnitude. A zero vector makes cosine undefined.

**Interview question:** what is a vector embedding?

**Practice answer:** I represent an item as numbers in a shared vector space. Similarity can be estimated by cosine or dot product, depending on normalization and model choice. I test retrieval on relevant examples rather than assuming similarity means truth.

**Try it:** Query Q and B = (4,2) point in the same direction: cosine is 1, dot product 10. Scaling changes dot product but not direction.

**Deep dive:**
- [NumPy dot](https://numpy.org/doc/stable/reference/generated/numpy.dot.html) — vector products.
- [scikit-learn cosine](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.pairwise.cosine_similarity.html) — normalization.

### A tiny neural layer, by hand

Two input features map into three output scores.

[Read the related chapter in the updated 2027 notebook](../notebooks/11-ai-maths-statistics.pdf#page=11)

**Meaning:** Matrix multiplication combines rows with columns. Inner dimensions must agree: a 1×2 row vector times 2×3 weights gives 1×3 output. A neural layer commonly adds bias and an activation after this linear operation.

**Interview question:** why do tensor shapes matter?

**Practice answer:** Shapes encode what each axis represents. Before multiplication I check the inner dimensions and the intended data layout; then I verify output shape. For batches, the batch axis carries independent examples.

**Try it:** For inputs 4×2 and weights 2×3, the output is 4×3. A 4×2 input times 3×2 weights is incompatible without a deliberate axes change.

**Deep dive:**
- [NumPy matmul](https://numpy.org/doc/stable/reference/generated/numpy.matmul.html) — matrix shape rules.
- [PyTorch Linear](https://docs.pytorch.org/docs/stable/generated/torch.nn.Linear.html) — layer shape and bias.

### How does a model learn from a mistake?

Simple prediction y = w × x; x = 1, target = 3.

[Read the related chapter in the updated 2027 notebook](../notebooks/11-ai-maths-statistics.pdf#page=21)

**Meaning:** Loss measures error. A gradient is the local rate of change of loss with respect to a parameter. Gradient descent moves against the gradient; step size is the learning rate. New loss is (1.8-3)^2 = 1.44.

**Interview question:** gradient descent in plain language?

**Practice answer:** I measure how wrong the prediction is, estimate how changing a weight affects that error, and step in the direction that reduces loss. I choose a learning rate and monitor held-out performance; decreasing training loss alone is not enough.

**Try it:** At w=3, gradient is zero for this toy convex loss. An overly large learning rate can overshoot. Real neural networks have many parameters and nonconvex losses.

**Deep dive:**
- [PyTorch autograd](https://docs.pytorch.org/tutorials/beginner/basics/autogradqs_tutorial.html) — gradient computation.
- [PyTorch optimization](https://docs.pytorch.org/tutorials/beginner/basics/optimization_tutorial.html) — training loop.

### A positive alert is not 90% certainty

Imagine 100 cases: 10 actual faults, 90 normal.

[Read the related chapter in the updated 2027 notebook](../notebooks/11-ai-maths-statistics.pdf#page=46)

**Meaning:** Conditional probability is the chance of A given B. The base rate matters: sensitivity 90% and false-positive rate 10% do not imply 90% of alerts are correct. Here precision is 50%, recall is 90%.

**Interview question:** why does accuracy miss rare events?

**Practice answer:** I separate actual prevalence, sensitivity and false alarms. With rare events, even a small false-positive rate can dominate alerts. I calculate **precision and recall** and choose thresholds based on real error costs.

**Try it:** If faults are 1 of 100 with the same detector rates, expected false alerts are about 9.9 versus 0.9 true alerts. Precision falls to about 8.3%.

**Deep dive:**
- [scikit-learn metrics](https://scikit-learn.org/stable/modules/model_evaluation.html) — precision and recall.
- [Google ML Crash Course](https://developers.google.com/machine-learning/crash-course/classification/accuracy-precision-recall) — classification metrics.

### Does 8 out of 10 prove the model is better?

A small pilot can be useful without settling the question.

[Read the related chapter in the updated 2027 notebook](../notebooks/11-ai-maths-statistics.pdf#page=41)

**Meaning:** For independent Bernoulli outcomes, this plug-in standard error estimates sampling variability, not dataset bias. A small sample has wider uncertainty. Repeated or correlated tasks violate independence assumptions.

**Interview question:** how do you compare model evaluations?

**Practice answer:** I use held-out, representative tasks, keep conditions consistent, and report counts and uncertainty rather than a single score. I compare paired results when models see the same tasks and investigate changed failures.

**Try it:** 80% from 100 tasks is more precise than 80% from 10 if assumptions hold. For small samples prefer an appropriate binomial interval (e.g. Wilson), not a naive normal interval.

**Deep dive:**
- [SciPy binomial](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.binomtest.html) — exact interval options.
- [NIST confidence bounds](https://www.itl.nist.gov/div898/handbook/prc/section2/prc241.htm) — binomial uncertainty.
